import atexit
import json
import os
import subprocess
import sys
import uuid
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from livekit.api import AccessToken, VideoGrants

# ── Launch agent worker in background ──────────────────────────────────────────
_agent_proc: subprocess.Popen | None = None

def start_agent():
    global _agent_proc
    agent_script = Path(__file__).parent / "agent.py"
    # Use 'start' (production) on Railway, 'dev' (with file-watching) locally
    mode = "start" if os.getenv("RAILWAY_ENVIRONMENT") else "dev"
    print(f"\n🤖  Starting AVA agent worker (mode={mode})…")
    _agent_proc = subprocess.Popen(
        [sys.executable, str(agent_script), mode],
        cwd=str(agent_script.parent),
    )
    print(f"   Agent PID: {_agent_proc.pid}\n")

def stop_agent():
    if _agent_proc and _agent_proc.poll() is None:
        print("\n🛑  Stopping agent worker…")
        _agent_proc.terminate()
        _agent_proc.wait(timeout=5)

atexit.register(stop_agent)

load_dotenv()

app = Flask(__name__, static_folder="static", static_url_path="")
CORS(app)

CONFIG_FILE = Path(__file__).parent / "config.json"

DEFAULT_CONFIG = {
    "instructions": "You are AVA, a warm helpful voice assistant.",
    "speaker": "aditya",
    "language": "unknown",
    "tts_language": "en-IN",
    "model": "sarvam-105b-conversations",
    "greeting": "Hello! I'm AVA. How can I help you today?"
}


def load_config():
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, encoding="utf-8") as f:
            return {**DEFAULT_CONFIG, **json.load(f)}
    return DEFAULT_CONFIG.copy()


def save_config(config):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


# ── Pages ───────────────────────────────────────────────────────────────────────
@app.route("/")
def dashboard():
    return send_from_directory(app.static_folder, "index.html")


@app.route("/talk")
def talk():
    return send_from_directory(app.static_folder, "talk.html")


# ── Config API ──────────────────────────────────────────────────────────────────
@app.route("/api/config", methods=["GET"])
def get_config():
    return jsonify(load_config())


@app.route("/api/config", methods=["POST"])
def update_config():
    data = request.json or {}
    config = {**load_config(), **data}
    save_config(config)
    return jsonify({"success": True, "config": config})


# ── LiveKit Token ───────────────────────────────────────────────────────────────
@app.route("/api/token")
def get_token():
    room = request.args.get("room", "ava-room")
    identity = request.args.get("name", f"user-{uuid.uuid4().hex[:6]}")

    api_key = os.getenv("LIVEKIT_API_KEY")
    api_secret = os.getenv("LIVEKIT_API_SECRET")
    livekit_url = os.getenv("LIVEKIT_URL")

    if not all([api_key, api_secret, livekit_url]):
        return jsonify({"error": "LiveKit credentials not configured in .env"}), 500

    token = (
        AccessToken(api_key, api_secret)
        .with_identity(identity)
        .with_name(identity)
        .with_grants(VideoGrants(
            room_join=True,
            room=room,
            can_publish=True,
            can_subscribe=True,
        ))
        .to_jwt()
    )

    return jsonify({"token": token, "url": livekit_url, "room": room})


# ── Run ─────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    port = int(os.getenv("PORT", 8080))
    start_agent()          # ← boots agent.py dev in background
    print(f"✅  AVA Dashboard  →  http://localhost:{port}")
    print(f"🎙️  Talk to AVA   →  http://localhost:{port}/talk\n")
    # use_reloader=False prevents Flask from launching a second agent process
    app.run(host="0.0.0.0", port=port, debug=False, use_reloader=False)
