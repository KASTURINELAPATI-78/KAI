import os
import requests
import sqlite3
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from database import create_database, save_message, get_messages, update_title, get_conversations, delete_conversation, DB_PATH

# Load environment variables from the .env file immediately
load_dotenv()

app = Flask(__name__)

# Pull the API key from your .env file
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

# Initialize the database on startup
create_database()

# ==========================================
# Core Page Routes
# ==========================================
@app.route("/")
def index():
    return render_template("index.html")

# ==========================================
# FIXED: Universal Response IDs for JavaScript
# ==========================================
@app.route("/new_chat", methods=["POST"])
def new_chat_route():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        # Create a new conversation row
        cursor.execute("INSERT INTO conversations (title, pinned) VALUES (?, ?)", ("Untitled Chat", 0))
        conversation_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # Return both keys so JavaScript will never read an 'undefined' ID
        return jsonify({
            "id": conversation_id,
            "conversation_id": conversation_id
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ==========================================
# API Routes for Sidebar & History
# ==========================================
@app.route("/conversations", methods=["GET"])
def conversations_route():
    try:
        return jsonify(get_conversations())
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/messages/<int:conversation_id>", methods=["GET"])
def get_messages_route(conversation_id):
    try:
        return jsonify(get_messages(conversation_id))
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ==========================================
# Chat Processing Route
# ==========================================
@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        conversation_id = data.get("conversation_id")
        user_message = data.get("message")

        # Fallback if conversation_id didn't generate correctly
        if not conversation_id or not user_message:
            return jsonify({
                "response": "Error: Missing validation fields or invalid conversation ID.",
                "error": "Missing validation requirements"
            }), 400

        # Safety Check for API key
        if not GEMINI_API_KEY:
            error_msg = "Configuration Error: API key missing from your .env file."
            return jsonify({"response": error_msg})

        # 1. Fetch existing chat history from the DB
        raw_history = get_messages(conversation_id)
        
        # 2. Build the JSON structure required by Gemini REST API
        contents_payload = []
        for msg in raw_history:
            api_role = "user" if msg["role"] == "user" else "model"
            contents_payload.append({
                "role": api_role,
                "parts": [{"text": msg["message"]}]
            })
            
        # 3. Append the brand new user message to the historical payload
        contents_payload.append({
            "role": "user",
            "parts": [{"text": user_message}]
        })

        # Save user message locally to DB
        save_message(conversation_id, "user", user_message)

        # 4. Fire the raw POST request straight to Google's backend endpoint
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
        headers = {
            "Content-Type": "application/json"
        }
        payload = {
            "contents": contents_payload
        }

        api_response = requests.post(url, headers=headers, json=payload)
        response_json = api_response.json()

        # 5. Safely extract text out of the nested JSON response mapping
        try:
            bot_response = response_json['candidates'][0]['content']['parts'][0]['text']
        except (KeyError, IndexError):
            error_msg = f"API Error: {response_json.get('error', {}).get('message', 'Invalid API key or bad response format')}"
            return jsonify({"response": error_msg})

        # Save AI reply locally to DB
        save_message(conversation_id, "bot", bot_response)

        # Auto-update conversational header if it's the first exchange
        if len(raw_history) == 0:
            new_title = " ".join(user_message.split()[:4])
            update_title(conversation_id, new_title)

        # Match exactly what data.response is expecting in script.js
        return jsonify({"response": bot_response})

    except Exception as e:
        return jsonify({"response": f"Internal Server Error: {str(e)}"})

# ==========================================
# Action Routes (Pinning & Deleting)
# ==========================================
@app.route("/pin/<int:conversation_id>", methods=["PUT"])
def pin_chat_route(conversation_id):
    try:
        data = request.get_json()
        is_pinned = data.get("pinned", False)
        
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("UPDATE conversations SET pinned = ? WHERE id = ?", (1 if is_pinned else 0, conversation_id))
        conn.commit()
        conn.close()
        
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/delete/<int:conversation_id>", methods=["DELETE"])
def delete_chat_route(conversation_id):
    try:
        delete_conversation(conversation_id)
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    import webbrowser
    import threading

    url = "http://127.0.0.1:5000"
    chrome_path = "C:/Program Files/Google/Chrome/Application/chrome.exe %s"

    def open_browser():
        try:
            webbrowser.get(chrome_path).open(url)
        except Exception:
            webbrowser.open(url)

    threading.Timer(1.5, open_browser).start()
    
    # FIXED: Turned reloader to True to let changes apply instantly
    app.run(debug=True, port=5000, use_reloader=True)