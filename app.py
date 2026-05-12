# =============================================================
# app.py — Main Flask Application
# FIXED: Uses absolute path for frontend folder
# =============================================================

import os
import uuid
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv

from intents import classify_intent
from faq_data import FAQ
from openrouter_api import ask_llm
from slots import get_available_slots
from patient_data import (
    start_collection, process_collection,
    is_collecting, get_collection_state
)
from reminder import get_reminder_message

load_dotenv()

# app.py is in backend/ — go up one level then into frontend/
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "frontend"))

print(f"[Setup] Frontend folder: {FRONTEND_DIR}")
print(f"[Setup] index.html exists: {os.path.exists(os.path.join(FRONTEND_DIR, 'index.html'))}")

app = Flask(
    __name__,
    static_folder=FRONTEND_DIR,
    static_url_path=""
)

CORS(app)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dental-secret-123")

conversation_histories = {}
MAX_HISTORY_LENGTH = 20


@app.route("/")
def serve_index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json()

    if not data or "message" not in data:
        return jsonify({"response": "Please send a message!"}), 400

    user_message = data.get("message", "").strip()
    session_id = data.get("session_id", str(uuid.uuid4()))

    if not user_message:
        return jsonify({"response": "Please type something! 😊", "session_id": session_id})

    print(f"\n[Chat] Session: {session_id[:8]}... | Message: '{user_message}'")

    if session_id not in conversation_histories:
        conversation_histories[session_id] = []

    history = conversation_histories[session_id]

    if is_collecting(session_id):
        response_text, is_complete = process_collection(session_id, user_message)
        _add_to_history(session_id, user_message, response_text, history)
        return jsonify({"response": response_text, "session_id": session_id})

    intent = classify_intent(user_message)
    print(f"[Chat] Intent: {intent}")

    if intent in FAQ:
        bot_response = FAQ[intent]

    elif intent == "appointment":
        slots_info = get_available_slots(5)
        collection_start = start_collection(session_id)
        bot_response = f"{slots_info}\n\n---\n\n{collection_start}"

    elif intent == "reminder":
        bot_response = get_reminder_message()

    else:
        print(f"[Chat] Sending to LLM...")
        bot_response = ask_llm(user_message, history)

    _add_to_history(session_id, user_message, bot_response, history)

    return jsonify({
        "response": bot_response,
        "session_id": session_id,
        "intent": intent
    })


@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({
        "status": "healthy",
        "clinic": "CDS Smile Dental Clinic",
        "frontend_dir": FRONTEND_DIR,
        "index_found": os.path.exists(os.path.join(FRONTEND_DIR, "index.html"))
    })


@app.route("/api/slots", methods=["GET"])
def get_slots():
    return jsonify({"slots": get_available_slots(7)})


def _add_to_history(session_id, user_msg, bot_msg, history):
    history.append({"role": "user", "content": user_msg})
    history.append({"role": "assistant", "content": bot_msg})
    if len(history) > MAX_HISTORY_LENGTH:
        conversation_histories[session_id] = history[-MAX_HISTORY_LENGTH:]


if __name__ == "__main__":
    print("\n" + "=" * 55)
    print("  🦷 CDS Smile AI Dental Receptionist — Starting Up")
    print("=" * 55)
    print(f"  Open in browser: http://localhost:5000")
    print(f"  Health check:    http://localhost:5000/api/health")
    print("=" * 55 + "\n")
    app.run(host="0.0.0.0", port=5000, debug=True)