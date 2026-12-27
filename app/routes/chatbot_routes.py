
from flask import Blueprint, request, jsonify, session
import uuid

from app.controllers.kinzo_chatbot_controller import (
    KinzoChatbotController
)


chatbot_bp = Blueprint(
    "chatbot",
    __name__,
    url_prefix="/api/chatbot"
)


# Retrieve conversation history
@chatbot_bp.route("/history", methods=["GET"])
def get_conversation_history():

    history = session.get("kinzo_conversation_history", [])

    return jsonify({
        "conversation_history": history
    }), 200


# Start a new conversation
@chatbot_bp.route("/new-conversation", methods=["POST"])
def new_conversation():

    session.pop("kinzo_conversation_history", None)
    session.pop("kinzo_last_product", None)
    session.pop("kinzo_preferences", None)

    return jsonify({
        "message": "New conversation started successfully."
    }), 200


# Process chatbot messages
@chatbot_bp.route("/message", methods=["POST"])
def process_message():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid request."
        }), 400

    message = data.get("message")

    if not isinstance(message, str) or not message.strip():
        return jsonify({
            "error": "Message cannot be empty."
        }), 400

    # Identify the shopper
    if "user_id" in session:
        shopper_id = f"customer_{session['user_id']}"
    else:
        shopper_id = session.get("kinzo_shopper_id")

        if not shopper_id:
            shopper_id = str(uuid.uuid4())
            session["kinzo_shopper_id"] = shopper_id

    # Retrieve previous conversation context
    last_product = session.get("kinzo_last_product")

    preferences = session.get("kinzo_preferences", [])

    if not isinstance(preferences, list):
        preferences = []

    # Process the message using KINZO
    result = KinzoChatbotController.process_message(
        message,
        last_product=last_product,
        shopper_id=shopper_id,
        preferences=preferences
    )

    if result is None:
        return jsonify({
            "error": "Unable to process message."
        }), 400

    # Save conversation history
    history = session.get("kinzo_conversation_history", [])

    if not isinstance(history, list):
        history = []

    history.append({
        "user": message,
        "assistant": result["response"]
    })

    session["kinzo_conversation_history"] = history[-20:]

    # Save conversation context
    session["kinzo_last_product"] = result.get("last_product")

    session["kinzo_preferences"] = result.get("preferences", [])

    return jsonify({
        "message": message,
        "intent": result["intent"],
        "response": result["response"],
        "product": result.get("product"),
        "conversation_history": session["kinzo_conversation_history"]
    }), 200
