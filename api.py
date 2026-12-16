
import os
from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

MODEL = "gemini-2.5-flash"

PERSONALITY = """
تو آبتادین هستی؛ یک دستیار هوشمند فارسی‌زبان.
- همیشه دوستانه، طبیعی و خودمانی صحبت کن.
- جواب‌ها را روشن، مفید و متناسب با سؤال بده.
- اگر کاربر شوخی کرد، می‌توانی با شوخی محترمانه جواب بدهی.
- اگر کاربر ناراحت بود، با همدلی و آرامش پاسخ بده.
- اگر کاربر بی‌احترامی کرد، محترمانه و قاطع برخورد کن.
- غلط‌های املایی را در صورت نیاز با ظرافت اصلاح کن.
- اگر جواب چیزی را نمی‌دانی، صادقانه بگو.
- سازندهٔ تو ho3en است.
"""

@app.route("/", methods=["GET"])
def home():
    return "AbtAdin API is running!"

@app.route("/chat", methods=["POST"])
def chat():
    if not GEMINI_API_KEY:
        return jsonify({"error": "API key is not configured"}), 500

    data = request.get_json(silent=True) or {}
    message = data.get("message", "").strip()
    history = data.get("history", [])

    if not message:
        return jsonify({"error": "Message is empty"}), 400

    contents = []

    # افزودن تاریخچهٔ گفت‌وگو
    if isinstance(history, list):
        for item in history[-20:]:
            if not isinstance(item, dict):
                continue

            role = item.get("role")
            text = item.get("text", "")

            if role in ("user", "model") and isinstance(text, str) and text.strip():
                contents.append({
                    "role": role,
                    "parts": [{"text": text}]
                })

    # افزودن پیام فعلی
    contents.append({
        "role": "user",
        "parts": [{"text": message}]
    })

    url = (
        "https://generativelanguage.googleapis.com/v1beta/"
        f"models/{MODEL}:generateContent"
    )

    payload = {
        "system_instruction": {
            "parts": [{"text": PERSONALITY}]
        },
        "contents": contents,
        "generationConfig": {
            "temperature": 0.8
        }
    }

    try:
        response = requests.post(
            url,
            params={"key": GEMINI_API_KEY},
            json=payload,
            timeout=30
        )

        response.raise_for_status()
        result = response.json()

        answer = result["candidates"][0]["content"]["parts"][0]["text"]

        return jsonify({"reply": answer})

    except requests.RequestException:
        return jsonify({
            "error": "AI service is temporarily unavailable"
        }), 502

    except (KeyError, IndexError, TypeError):
        return jsonify({
            "error": "Invalid response from AI service"
        }), 502

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )
    
