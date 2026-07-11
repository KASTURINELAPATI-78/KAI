import os
import requests
from dotenv import load_dotenv

# Load API Key
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

URL = (
    f"https://generativelanguage.googleapis.com/v1beta/models/"
    f"gemini-2.5-flash:generateContent?key={API_KEY}"
)


def get_gemini_response(history):

    headers = {
        "Content-Type": "application/json"
    }

    contents = []

    # Convert database messages into Gemini format
    for msg in history:

        role = msg["role"]
        message = msg["message"]

        if role == "user":
            gemini_role = "user"
        else:
            gemini_role = "model"

        contents.append({
            "role": gemini_role,
            "parts": [
                {
                    "text": message
                }
            ]
        })

    body = {
        "contents": contents
    }

    response = requests.post(
        URL,
        headers=headers,
        json=body
    )

    if response.status_code == 200:

        result = response.json()

        return result["candidates"][0]["content"]["parts"][0]["text"]

    print(response.text)

    return "Error: Unable to get response from Gemini."