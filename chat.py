import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()                      # reads .env
client = OpenAI(api_key=os.environ["GROQ_API_KEY"],
                base_url="https://api.groq.com/openai/v1")

history = [{"role": "system",
            "content": "You are a store support agent. Reply in one or two short sentences."}]

while True:
    text = input("You: ")
    if text == "quit":
        break
    history.append({"role": "user", "content": text})
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b", messages=history)
    reply = response.choices[0].message.content
    history.append({"role": "assistant", "content": reply})
    print("Agent:", reply)