from agent import client

def transcribe(path):
    with open(path, "rb") as audio:
        result = client.audio.transcriptions.create(
            model="whisper-large-v3-turbo", file=audio)
    return result.text.strip()