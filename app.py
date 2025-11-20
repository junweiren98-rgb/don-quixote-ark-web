import os
import json
import requests
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

BASE_URL = os.getenv("ARK_BASE_URL", "https://ark.cn-beijing.volces.com/api/v3")
MODEL_ID = os.getenv("ARK_MODEL_ID")
API_KEY = os.getenv("ARK_API_KEY")

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/api/chat")
def chat():
    text = (request.json or {}).get("text") or "你好"
    endpoint = BASE_URL.rstrip("/") + "/chat/completions"
    payload = {"model": MODEL_ID, "messages": [{"role": "user", "content": text}]}
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {API_KEY}"}
    resp = requests.post(endpoint, headers=headers, data=json.dumps(payload), timeout=60)
    try:
        data = resp.json()
    except ValueError:
        return jsonify({"error": "non_json", "status": resp.status_code, "text": resp.text}), 500
    if resp.status_code >= 400 or "error" in data:
        return jsonify(data), 400
    choices = data.get("choices") or []
    if not choices:
        return jsonify(data), 500
    content = choices[0].get("message", {}).get("content", "")
    return jsonify({"reply": content})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))