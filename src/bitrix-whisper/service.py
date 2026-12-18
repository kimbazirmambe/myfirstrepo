import hmac
import os
from tempfile import TemporaryFile
from threading import Lock

from flask import Flask, abort, request
from faster_whisper import WhisperModel

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 48 * 1024 * 1024
worker = Lock()
model = None


@app.get("/health")
def health():
    return {"ready": bool(os.environ.get("WHISPER_TOKEN"))}


@app.post("/transcribe")
def transcribe():
    global model
    token = os.environ.get("WHISPER_TOKEN")
    if not token or not hmac.compare_digest(
        request.headers.get("Authorization", "").encode(), ("Bearer " + token).encode()
    ):
        abort(403)
    if not worker.acquire(blocking=False):
        return {"error": "busy"}, 429, {"Retry-After": "30"}
    try:
        with TemporaryFile() as audio:
            while chunk := request.stream.read(65536):
                audio.write(chunk)
            if not audio.tell():
                abort(400)
            audio.seek(0)
            if model is None:
                model = WhisperModel("/app/model", device="cpu", compute_type="int8", cpu_threads=2)
            segments, _ = model.transcribe(audio, language="ru", vad_filter=True)
            return {"text": " ".join(s.text.strip() for s in segments).strip()}
    finally:
        worker.release()
