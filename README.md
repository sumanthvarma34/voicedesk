# VoiceDesk: voice AI support agent

A support agent that takes typed or spoken questions, checks an order and replies with speech.

Audio -> Whisper (speech-to-text) -> LLM with tools -> edge-tts (text-to-speech)

## Run
1. `pip install -r requirements.txt`
2. Create `.env` containing `GROQ_API_KEY=your_key`
3. `uvicorn web:app --reload`, then open http://localhost:8000
4. Optional: set TICKET_WEBHOOK_URL in .env to receive support tickets.

Try: "Where is order 1001? My phone ends 4321."

## Design choices
- Phone digits are checked in code, not only in the prompt.
- Tool calls are limited to 5 rounds per turn.

## Limitations
Demo data, conversations are held in memory and lost on restart, no live microphone or streaming.