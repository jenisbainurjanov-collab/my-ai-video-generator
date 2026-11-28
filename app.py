
import os
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)

CORS(app, resources={
    r"/api/*": {
        "origins": "https://jenisbainurjanov-collab.github.io"
    }
})

API = "https://apihub.agnes-ai.com"
MODEL = "agnes-video-2.5-flash"

def headers():
    key = os.environ.get("AGNES_API_KEY")
    if not key:
        raise ValueError("API калит топилмади")
    return {
        "Authorization": "Bearer " + key,
        "Content-Type": "application/json"
    }

@app.route("/")
def home():
    return "Jenis AI Video server ishlayapti!"

@app.route("/api/generate", methods=["POST"])
def generate():
    try:
        data = request.get_json(silent=True) or {}
        prompt = str(data.get("prompt", "")).strip()
        ratio = data.get("ratio", "9:16")
        seconds = str(data.get("seconds", 5))

        if not prompt:
            return jsonify({"error": "Видео ғоясини ёзинг"}), 400

        if len(prompt) > 2000:
            return jsonify({"error": "Матн жуда узун"}), 400

        if ratio not in ["9:16", "16:9", "1:1"]:
            return jsonify({"error": "Видео ўлчами нотўғри"}), 400

        if seconds not in ["4", "5", "6", "7", "8", "9", "10", "11", "12"]:
            return jsonify({"error": "Давомийлик нотўғри"}), 400

        payload = {
            "model": MODEL,
            "prompt": prompt,
            "mode": "text",
            "seconds": seconds,
            "size": "720P",
            "aspect_ratio": ratio
        }

        response = requests.post(
            API + "/v1/videos",
            headers=headers(),
            json=payload,
            timeout=45
        )
        response.raise_for_status()
        result = response.json()

        video_id = result.get("video_id") or result.get("id")

        if not video_id:
            return jsonify({"error": "Видео вазифаси ID берилмади"}), 502

        return jsonify({"video_id": video_id})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/status", methods=["GET"])
def status():
    try:
        video_id = request.args.get("video_id", "").strip()

        if not video_id:
            return jsonify({"error": "Видео ID керак"}), 400

        response = requests.get(
            API + "/agnesapi",
            headers=headers(),
            params={
                "video_id": video_id,
                "model_name": MODEL
            },
            timeout=45
        )
        response.raise_for_status()
        result = response.json()

        return jsonify({
            "status": result.get("status"),
            "url": result.get("url"),
            "error": result.get("error")
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
