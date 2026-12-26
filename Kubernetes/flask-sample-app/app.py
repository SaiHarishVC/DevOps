from flask import Flask
import socket

app = Flask(__name__)

@app.route("/")
def home():
    hostname = socket.gethostname()
    return f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>Sai's Test App</title>
        <style>
            body {{
                font-family: system-ui, -apple-system, sans-serif;
                background: #0f172a;
                color: #f8fafc;
                display: flex;
                justify-content: center;
                align-items: center;
                height: 100vh;
                margin: 0;
            }}
            .card {{
                background: #1e293b;
                padding: 2rem 3rem;
                border-radius: 12px;
                box-shadow: 0 10px 25px rgba(0, 0, 0, 0.4);
                text-align: center;
                max-width: 480px;
            }}
            h1 {{ color: #38bdf8; margin-bottom: 0.5rem; }}
            .badge {{
                display: inline-block;
                background: #0284c7;
                color: white;
                padding: 0.25rem 0.75rem;
                border-radius: 999px;
                font-size: 0.85rem;
                margin-top: 1rem;
            }}
            p {{ color: #cbd5e1; line-height: 1.6; }}
        </style>
    </head>
    <body>
        <div class="card">
            <h1>Hi, this is Sai!</h1>
            <p>Static test app running successfully on <strong>Flask + Docker + Kubernetes</strong>.</p>
            <p><strong>Pod / Container Hostname:</strong> <code>{hostname}</code></p>
            <div class="badge">Listening on Port 5000</div>
        </div>
    </body>
    </html>
    """

@app.route("/health")
def health():
    return {"status": "ok", "owner": "Sai"}, 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)


