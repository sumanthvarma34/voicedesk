import base64, os, tempfile
from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import HTMLResponse
from agent import run_turn, new_history
from stt import transcribe
from tts import speak

app = FastAPI()
sessions = {}   # session ID -> conversation history
@app.get("/", response_class=HTMLResponse)
def home():
    with open("index.html", encoding="utf-8") as f:
        return f.read()

@app.post("/talk")
def talk(text: str = Form(""), audio: UploadFile | None = File(None), session_id: str = Form(...)):
    with tempfile.TemporaryDirectory() as folder:
        if audio:
            path = os.path.join(folder, "in" + os.path.splitext(audio.filename)[1])
            with open(path, "wb") as f:
                f.write(audio.file.read())
            text = transcribe(path)
        if not text.strip():
            return {"heard": "", "reply": "Please type or upload something.", "audio": ""}
        reply = run_turn(text, sessions.setdefault(session_id, new_history()))
        out = os.path.join(folder, "reply.mp3")
        speak(reply, out)
        with open(out, "rb") as f:
            sound = base64.b64encode(f.read()).decode()
    return {"heard": text, "reply": reply, "audio": sound}