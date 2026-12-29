import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.after_request
def cors(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return response

@app.get("/")
def home():
    return "Chatgot2 server is running!"

@app.post("/chat")
def chat():
    data = request.get_json(silent=True) or {}
    messages = data.get("messages", [])

    if not isinstance(messages, list) or not messages:
        return jsonify(reply="Please send a message."), 400

    if len(messages) > 20:
        return jsonify(reply="Conversation too long."), 400

    for msg in messages:
        if not isinstance(msg, dict):
            return jsonify(reply="Invalid message."), 400
        if msg.get("role") not in ("user", "assistant"):
            return jsonify(reply="Invalid role."), 400
        if not isinstance(msg.get("content"), str):
            return jsonify(reply="Invalid content."), 400
        if len(msg["content"]) > 4000:
            return jsonify(reply="Message too long."), 400

    key = os.getenv("OPENAI_API_KEY")
    if not key:
        return jsonify(reply="AI is not configured yet."), 503

    try:
        r = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": "Bearer " + key},
            json={"model": "gpt-4o-mini", "messages": messages},
            timeout=30
        )
        r.raise_for_status()
        reply = r.json()["choices"][0]["message"]["content"]
        return jsonify(reply=reply)
    except requests.RequestException:
        return jsonify(reply="AI temporarily unavailable."), 502
