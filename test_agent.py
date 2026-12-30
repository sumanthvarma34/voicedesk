import os
os.environ.setdefault("GROQ_API_KEY", "dummy")   # no real key needed

from agent import get_order_status

def test_correct_digits_show_status():
    assert get_order_status("1001", "4321") == {"status": "out for delivery"}

def test_wrong_digits_are_refused():
    assert "error" in get_order_status("1001", "0000")

def test_unknown_order_is_refused():
    assert "error" in get_order_status("9999", "4321")

from agent import new_history

def test_histories_are_separate():
    a, b = new_history(), new_history()
    a.append({"role": "user", "content": "secret"})
    assert len(b) == 1

from agent import create_ticket

def test_ticket_without_webhook(monkeypatch):
    monkeypatch.delenv("TICKET_WEBHOOK_URL", raising=False)
    assert "error" in create_ticket("Damaged item")

from types import SimpleNamespace
import agent

def test_run_turn_returns_reply(monkeypatch):
    msg = SimpleNamespace(tool_calls=None, content="Hello",
                          model_dump=lambda **_: {"role": "assistant", "content": "Hello"})
    response = SimpleNamespace(choices=[SimpleNamespace(message=msg)])
    monkeypatch.setattr(agent.client.chat.completions, "create", lambda **_: response)
    assert agent.run_turn("hi", agent.new_history()) == "Hello"