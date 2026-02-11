from flask import Flask, request, jsonify, render_template
from googletrans import Translator
from gtts import gTTS
from flask_cors import CORS
import os
import uuid
from datetime import datetime

app = Flask(__name__)
CORS(app)

translator = Translator()

# Create static folder if not exists
if not os.path.exists("static"):
    os.makedirs("static")

translation_history = []


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/translate", methods=["POST"])
def translate_text():
    try:
        data = request.json
        text = data.get("text")
        target_language = data.get("language")

        if not text:
            return jsonify({"error": "Text is required"}), 400

        # Auto detect source language
        detected = translator.detect(text)
        source_language = detected.lang

        # Translate
        translated = translator.translate(text, dest=target_language)
        translated_text = translated.text

        # Generate unique audio file
        filename = f"{uuid.uuid4()}.mp3"
        audio_path = os.path.join("static", filename)

        # Convert to speech
        tts = gTTS(text=translated_text, lang=target_language)
        tts.save(audio_path)

        # Store history
        translation_history.append({
            "original_text": text,
            "source_language": source_language,
            "target_language": target_language,
            "translated_text": translated_text,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

        return jsonify({
            "original_text": text,
            "source_language": source_language,
            "target_language": target_language,
            "translated_text": translated_text,
            "audio_url": f"/static/{filename}"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/history", methods=["GET"])
def get_history():
    return jsonify(translation_history)


@app.route("/clear-history", methods=["DELETE"])
def clear_history():
    translation_history.clear()
    return jsonify({"message": "History cleared successfully"})


if __name__ == "__main__":
    app.run(debug=True)
