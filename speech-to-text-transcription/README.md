# Speech-to-Text Transcription

A simple Flask web app that converts uploaded audio recordings into text using Python's SpeechRecognition library.

## Features

- Upload audio files
- Supports WAV, MP3, M4A, FLAC, and OGG
- Converts audio to WAV when needed
- Uses Google Speech Recognition through the SpeechRecognition package
- Shows transcription in the browser
- Copy transcription button

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt