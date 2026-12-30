import json, os, uuid, httpx
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.environ["GROQ_API_KEY"],
                base_url="https://api.groq.com/openai/v1")


ORDERS = {"1001": {"status": "out for delivery", "phone_last4": "4321"},
          "1002": {"status": "shipped", "phone_last4": "9876"}}

def create_ticket(summary):
    ticket = {"id": uuid.uuid4().hex[:6], "summary": summary}
    url = os.getenv("TICKET_WEBHOOK_URL")
    if not url:
        return {"error": "Ticket system is not configured."}
    try:
        httpx.post(url, json=ticket, timeout=5).raise_for_status()
    except httpx.HTTPError:
        return {"error": "Could not reach the ticket system."}
    return {"ticket_id": ticket["id"]}

def get_order_status(order_id, phone_last4):
    order = ORDERS.get(order_id)
    if not order or order["phone_last4"] != phone_last4:
        return {"error": "Order number and phone digits do not match."}
    return {"status": order["status"]}

# 2. The description the model reads
TOOLS = [{"type": "function", "function": {
    "name": "get_order_status",
    "description": "Look up an order after checking the caller's phone digits",
    "parameters": {"type": "object",
                   "properties": {"order_id": {"type": "string"},
                                  "phone_last4": {"type": "string"}},
                   "required": ["order_id", "phone_last4"]}}}]

TOOLS.append({"type": "function", "function": {
    "name": "create_ticket",
    "description": "Raise a ticket for a human when the customer has a complaint or you cannot help",
    "parameters": {"type": "object",
                   "properties": {"summary": {"type": "string"}},
                   "required": ["summary"]}}})

FUNCTIONS = {"get_order_status": get_order_status, "create_ticket": create_ticket}

def new_history():
    return [{"role": "system",
             "content": "You are a store support agent. Reply in one or two short sentences. "
                        "If the caller has already given the order number and last 4 phone digits, "
                        "call get_order_status immediately without asking them to confirm. "
                        "Ask only for details that are missing. Never guess them."}]

def run_turn(text, history):
    args = json.loads(call.function.arguments)
    result = get_order_status(**args)
    try:
        args = json.loads(call.function.arguments)
        result = FUNCTIONS[call.function.name](**args)
    except (ValueError, KeyError, TypeError):
        args, result = {}, {"error": "Invalid tool call."}
    history.append({"role": "user", "content": text})
    for _ in range(5):                      # limit, so it can't loop forever
        msg = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=history, tools=TOOLS).choices[0].message
        history.append(msg.model_dump(exclude_none=True, include={"role", "content", "tool_calls"}))
        if not msg.tool_calls:              # normal answer: we're done
            return msg.content
        for call in msg.tool_calls:         # model wants a tool
            args = json.loads(call.function.arguments)
            result = get_order_status(**args)
            print("  [tool]", args, "->", result)
            history.append({"role": "tool", "tool_call_id": call.id,
                            "content": json.dumps(result)})
    return "Let me connect you to a human."

if __name__ == "__main__":
    from stt import transcribe
    from tts import speak
    history = new_history()
    while (text := input("You (text or audio file): ")) != "quit":
        if text.endswith((".m4a", ".wav", ".mp3")):
            text = transcribe(text)
            print("  [heard]", text)
        reply = run_turn(text, history)
        print("Agent:", reply)
        speak(reply, "reply.mp3")