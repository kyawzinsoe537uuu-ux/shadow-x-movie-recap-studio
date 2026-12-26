import os
import json
from flask import Flask, request, jsonify, send_from_directory
from google import genai

app = Flask(__name__, static_folder=".")


@app.route("/")
def index():
    return send_from_directory(".", "index.html")


@app.route("/api/recap", methods=["POST", "OPTIONS"])
def create_recap():
    if request.method == "OPTIONS":
        return jsonify({"ok": True}), 200

    data = request.get_json(force=True) or {}
    story = (data.get("story") or "").strip()
    tone = data.get("tone") or "youtuber_hype"
    fmt = data.get("format") or "tiktok_60s"
    visual_style = data.get("visualStyle") or "Cinematic film, 8k"
    character_lock = data.get("characterLock") or ""
    camera_aspect = data.get("cameraAspect") or "9:16 vertical"

    if not story:
        return jsonify({"error": "Story text is required"}), 400

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return jsonify({"error": "GEMINI_API_KEY not configured"}), 500

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are a professional Movie Recap scriptwriter and AI visual prompt director.
Write output in Burmese for narration and titles, while keeping visual image/video prompts in clear English.

Tone: {tone}
Format: {fmt}
Visual Style: {visual_style}
Character Lock: {character_lock}
Camera & Aspect: {camera_aspect}

Source Story:
{story}

Return strictly valid JSON with keys:
- "fullScript": string (structured hook, progression, twist, CTA)
- "voiceover": string (clean voiceover narration without stage markers)
- "meta": string (title ideas, hook, and hashtags)
- "scenes": array of objects with {{"index": number, "narration": string, "prompt": string}}
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config={"response_mime_type": "application/json"},
    )

    try:
        parsed = json.loads(response.text)
        return jsonify(parsed)
    except Exception:
        return jsonify({
            "fullScript": response.text,
            "voiceover": response.text,
            "meta": "",
            "scenes": []
        })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
