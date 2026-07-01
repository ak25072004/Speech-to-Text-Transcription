import os
import uuid
from pathlib import Path

import speech_recognition as sr
from flask import Flask, jsonify, render_template, request
from pydub import AudioSegment


app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {"wav", "mp3", "m4a", "flac", "ogg"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def convert_to_wav(input_path):
    extension = input_path.suffix.lower().replace(".", "")
    if extension == "wav":
        return input_path

    output_path = input_path.with_suffix(".wav")
    audio = AudioSegment.from_file(input_path, format=extension)
    audio.export(output_path, format="wav")
    return output_path


def transcribe_audio(audio_path):
    recognizer = sr.Recognizer()

    with sr.AudioFile(str(audio_path)) as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        audio_data = recognizer.record(source)

    try:
        text = recognizer.recognize_google(audio_data)
        return text
    except sr.UnknownValueError:
        return "Could not understand the audio."
    except sr.RequestError:
        return "Speech recognition service is unavailable. Please check your internet connection."


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/transcribe", methods=["POST"])
def transcribe():
    if "audio" not in request.files:
        return jsonify({"error": "No audio file uploaded."}), 400

    file = request.files["audio"]

    if file.filename == "":
        return jsonify({"error": "Please choose an audio file."}), 400

    if not allowed_file(file.filename):
        return jsonify({
            "error": "Unsupported file type. Use WAV, MP3, M4A, FLAC, or OGG."
        }), 400

    extension = file.filename.rsplit(".", 1)[1].lower()
    filename = f"{uuid.uuid4()}.{extension}"
    input_path = UPLOAD_DIR / filename

    file.save(input_path)

    try:
        wav_path = convert_to_wav(input_path)
        text = transcribe_audio(wav_path)

        return jsonify({
            "filename": file.filename,
            "transcription": text
        })
    except Exception as error:
        return jsonify({"error": str(error)}), 500
    finally:
        for path in UPLOAD_DIR.glob(f"{input_path.stem}.*"):
            try:
                os.remove(path)
            except OSError:
                pass


if __name__ == "__main__":
    app.run(debug=True)