
import os
from flask import Flask, jsonify, request

app = Flask(__name__)

APP_NAME = os.getenv("APP_NAME", "backend")
APP_VERSION = os.getenv("APP_VERSION", "v1")
POD_NAME = os.getenv("POD_NAME", "unknown")
NAMESPACE = os.getenv("NAMESPACE", "default")


@app.get("/")
def home():
    return jsonify(
        message="Hello from the Kubernetes Gateway API demo",
        app=APP_NAME,
        version=APP_VERSION,
        pod=POD_NAME,
        namespace=NAMESPACE,
        path=request.path,
        hint="Try /get to demonstrate URL rewriting."
    )


@app.get("/get")
def get_endpoint():
    return jsonify(
        message="You reached /get",
        app=APP_NAME,
        version=APP_VERSION,
        pod=POD_NAME,
        path=request.path
    )


@app.get("/replace")
def replace_endpoint():
    return jsonify(
        message="URL rewrite worked: request arrived at /replace",
        app=APP_NAME,
        version=APP_VERSION,
        pod=POD_NAME,
        path=request.path
    )


@app.get("/replace/<path:subpath>")
def replace_subpath(subpath):
    return jsonify(
        message="URL rewrite worked!",
        rewritten_path=request.path,
        original_subpath=subpath,
        app=APP_NAME,
        version=APP_VERSION,
        pod=POD_NAME
    )


@app.get("/health")
def health():
    return jsonify(status="ok", app=APP_NAME, version=APP_VERSION), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3000)
