import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.after_request
def cors(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response

@app.route("/")
def home():
    return "Chatgot2 server is running!"

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    messages = data.get("messages", [])

    if not messages:
        return jsonify(reply="Please send a message.")

    try:
        r = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": "Bearer " + os.environ["OPENAI_API_KEY"]
            },
            json={
                "model": "gpt-4o-mini",
                "messages": messages[-10:]
            },
            timeout=30
        )
        result = r.json()
        reply = result["choices"][0]["message"]["content"]
        return jsonify(reply=reply)
    except Exception:
        return jsonify(reply="Server error. Please try again."), 500
