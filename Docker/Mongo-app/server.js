let express = require('express');
let path = require('path');
let MongoClient = require('mongodb').MongoClient;
let ObjectId = require('mongodb').ObjectId;
let app = express();

// express has body parsing built in since 4.16 (no body-parser package needed)
app.use(express.urlencoded({
  extended: true
}));
app.use(express.json());

// ---------------------------------------------------------------------------
// Configuration (new)
// Environment variables override the defaults, so the same code runs locally,
// as a docker container and in docker-compose without code changes:
//   MONGO_URL          full connection string, wins over everything else
//   MONGO_DB_USERNAME / MONGO_DB_PWD   (already set in the Dockerfile)
//   MONGO_DB_HOST      "localhost:27017" locally, "mongodb" in the container
//   MONGO_DB_NAME      database name (default "useracc_db"; override if your
//                      setup uses a different name, e.g. MONGO_DB_NAME=my-db)
//   PORT               defaults to 3000
// ---------------------------------------------------------------------------
const PORT = process.env.PORT || 3000;
const DATABASE_NAME = process.env.MONGO_DB_NAME || process.env.DATABASE_NAME || "useracc_db";
const COLLECTION_NAME = "users";
// safety cap so a huge collection can never hang the page
const MAX_RECORDS_RETURNED = 200;

function resolveMongoUrl() {
  if (process.env.MONGO_URL) return process.env.MONGO_URL;

  let user = process.env.MONGO_DB_USERNAME || "admin";
  let pwd = process.env.MONGO_DB_PWD || "password";
  let host = process.env.MONGO_DB_HOST || "localhost:27017";
  return "mongodb://" + encodeURIComponent(user) + ":" + encodeURIComponent(pwd) + "@" + host;
}

let mongoUrl = resolveMongoUrl();

// serverSelectionTimeoutMS keeps requests failing fast (503) instead of hanging
// for the default 30s when MongoDB is unreachable
// (useNewUrlParser/useUnifiedTopology are gone: mongodb driver 4+ made them
// default behavior, passing them only produces deprecation warnings)
let mongoClientOptions = { serverSelectionTimeoutMS: 5000 };

// ---------------------------------------------------------------------------
// Mongo connection reuse (new)
// The original code opened a fresh connection on every request. We connect
// once and reuse the client; if the connection drops we transparently
// reconnect on the next request.
// ---------------------------------------------------------------------------
let mongoClient = null;
let mongoConnecting = null;

async function getDb() {
  // driver 4+ auto-reconnects internally, so an existing client is always
  // usable (the isConnected() check of driver 3.x was removed in driver 4)
  if (mongoClient) {
    return mongoClient.db(DATABASE_NAME);
  }
  if (!mongoConnecting) {
    console.log("Connecting to MongoDB:", mongoUrl.replace(/:\/\/.*@/, "://***@"));
    mongoConnecting = MongoClient.connect(mongoUrl, mongoClientOptions)
      .then(function (client) {
        mongoClient = client;
        mongoConnecting = null;
        console.log("Connected to MongoDB");
        return client;
      })
      .catch(function (err) {
        mongoConnecting = null;
        throw err;
      });
  }
  await mongoConnecting;
  return mongoClient.db(DATABASE_NAME);
}

function sendDbError(res, err) {
  console.error("Database error:", err.message);
  res.status(503).json({ error: "Database unavailable", details: err.message });
}

// ---------------------------------------------------------------------------
// Middleware (new): request logging, CORS, error handling
// ---------------------------------------------------------------------------
app.use(function (req, res, next) {
  let start = Date.now();
  res.on("finish", function () {
    console.log(req.method + " " + req.originalUrl + " -> " + res.statusCode + " (" + (Date.now() - start) + "ms)");
  });
  next();
});

// Allow the page to be served from another origin (e.g. a static server or
// nginx) while the API runs on port 3000.
app.use(function (req, res, next) {
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS");
  res.setHeader("Access-Control-Allow-Headers", "Content-Type, Accept");
  if (req.method === "OPTIONS") return res.sendStatus(204);
  next();
});

// ---------------------------------------------------------------------------
// Routes
// ---------------------------------------------------------------------------
app.get('/', function (req, res) {
  res.sendFile(path.join(__dirname, "index.html"));
});

// Serve either bundled picture: /profile-picture or /profile-picture?version=2
// Unknown versions get a 404 instead of silently falling back to photo 1.
app.get('/profile-picture', function (req, res) {
  let version = req.query.version === undefined ? "1" : String(req.query.version);
  if (version !== "1" && version !== "2") {
    return res.status(404).json({ error: "Profile picture not found. Valid versions: 1, 2" });
  }
  res.sendFile(path.join(__dirname, "images", "profile-" + version + ".jpg"), function (err) {
    if (err && !res.headersSent) {
      res.status(404).json({ error: "Profile picture not found" });
    }
  });
});

// Health check for docker HEALTHCHECK / kubernetes probes.
// Returns 200 while the app is up; "db" tells you whether MongoDB is reachable.
// Wire it into the Dockerfile with:
//   HEALTHCHECK CMD wget -qO- http://localhost:3000/health || exit 1
app.get('/health', async function (req, res) {
  let db = "disconnected";
  let dbError = null;
  try {
    let database = await getDb();
    await database.command({ ping: 1 });
    db = "connected";
  } catch (err) {
    // keep app status "ok" but report the db state and why it failed
    dbError = err.message;
  }
  let body = {
    status: "ok",
    db: db,
    uptimeSeconds: Math.round(process.uptime()),
    timestamp: new Date().toISOString()
  };
  if (dbError) body.dbError = dbError;
  res.json(body);
});

// ---------------------------------------------------------------------------
// Profile validation (new)
// Only whitelisted fields are stored, strings are trimmed and length-capped,
// the email must look like an email, and profilePicture must be "1" or "2".
// A name is required for every stored record.
// ---------------------------------------------------------------------------
let PROFILE_FIELDS = ["name", "email", "interests", "profilePicture"];
let MAX_LENGTHS = { name: 80, email: 120, interests: 300 };
let EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function validateProfile(body) {
  let errors = [];
  let value = {};

  PROFILE_FIELDS.forEach(function (field) {
    let raw = body[field];
    if (raw === undefined || raw === null) return; // optional field
    if (typeof raw !== "string") {
      errors.push(field + " must be a string");
      return;
    }
    let trimmed = raw.trim();
    if (field === "email" && trimmed && !EMAIL_RE.test(trimmed)) {
      errors.push("email is not a valid email address");
    }
    if (field === "profilePicture" && trimmed !== "" && trimmed !== "1" && trimmed !== "2") {
      errors.push("profilePicture must be 1 or 2");
    }
    if (MAX_LENGTHS[field] && trimmed.length > MAX_LENGTHS[field]) {
      errors.push(field + " is too long (max " + MAX_LENGTHS[field] + " characters)");
    }
    value[field] = trimmed;
  });

  // name is required for a new record; anything the client sent that is not
  // whitelisted (e.g. userid) is simply ignored
  if (!value.name) errors.push("name is required");

  return { ok: errors.length === 0, errors: errors, value: value };
}

// ---------------------------------------------------------------------------
// Multi-record mode: every POST /update-profile creates a NEW record with its
// own _id (insertOne). The old version updated the same fixed document
// ({ userid: 1 }) on every call, which is why only one record ever existed.
// ---------------------------------------------------------------------------
app.post('/update-profile', async function (req, res) {
  let check = validateProfile(req.body || {});
  if (!check.ok) {
    return res.status(400).json({ error: "Validation failed", details: check.errors });
  }

  let now = new Date().toISOString();
  let record = Object.assign({}, check.value, {
    createdAt: now,
    updatedAt: now
  });

  try {
    let db = await getDb();
    let result = await db.collection(COLLECTION_NAME).insertOne(record);
    console.log("Saved new record " + result.insertedId + " (" + DATABASE_NAME + "." + COLLECTION_NAME + ")");
    res.status(201).json(Object.assign({}, record, { _id: result.insertedId }));
  } catch (err) {
    sendDbError(res, err);
  }
});

// Return ALL stored records, newest first, as { count, records: [...] }.
app.get('/get-profile', async function (req, res) {
  try {
    let db = await getDb();
    let records = await db.collection(COLLECTION_NAME)
      .find({})
      .sort({ createdAt: -1, _id: -1 })
      .limit(MAX_RECORDS_RETURNED)
      .toArray();
    res.json({ count: records.length, records: records });
  } catch (err) {
    sendDbError(res, err);
  }
});

// Delete ONE record by id: DELETE /delete-profile?id=<recordId>
// (the id is also accepted in the JSON body as { "id": "..." }).
app.delete('/delete-profile', async function (req, res) {
  let id = req.query.id || (req.body && req.body.id);
  if (!id) {
    return res.status(400).json({ error: "Validation failed", details: ["id is required (query ?id= or JSON body)"] });
  }
  let objectId;
  try {
    objectId = new ObjectId(String(id));
  } catch (err) {
    return res.status(400).json({ error: "Validation failed", details: ["id is not a valid record id"] });
  }
  try {
    let db = await getDb();
    let result = await db.collection(COLLECTION_NAME).deleteOne({ _id: objectId });
    if (result.deletedCount === 0) {
      return res.status(404).json({ error: "Record not found" });
    }
    res.json({ deleted: true, deletedCount: result.deletedCount });
  } catch (err) {
    sendDbError(res, err);
  }
});

// JSON 404 for unknown routes instead of an HTML Express error page
app.use(function (req, res) {
  res.status(404).json({ error: "Not found" });
});

// Central error handler: malformed JSON etc. arrive here
app.use(function (err, req, res, next) {
  console.error("Unhandled error:", err.message);
  if (res.headersSent) return next(err);
  if (err.type === "entity.parse.failed") {
    return res.status(400).json({ error: "Malformed JSON body" });
  }
  res.status(500).json({ error: "Internal server error" });
});

// ---------------------------------------------------------------------------
// Start server + graceful shutdown (new)
// SIGTERM is what "docker stop" sends, so in-flight requests finish and the
// mongo connection is closed cleanly.
// ---------------------------------------------------------------------------
let server = app.listen(PORT, function () {
  console.log("app listening on port " + PORT + "! (db: " + DATABASE_NAME + ")");
});

function shutdown() {
  console.log("Shutting down gracefully...");
  server.close(function () {
    if (mongoClient) {
      mongoClient.close().catch(function () {});
    }
    process.exit(0);
  });
  // safety net if some connection refuses to close
  setTimeout(function () { process.exit(0); }, 10000).unref();
}

process.on('SIGTERM', shutdown);
process.on('SIGINT', shutdown);
