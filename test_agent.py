import os
os.environ.setdefault("GROQ_API_KEY", "dummy")   # no real key needed

from agent import get_order_status

def test_correct_digits_show_status():
    assert get_order_status("1001", "4321") == {"status": "out for delivery"}

def test_wrong_digits_are_refused():
    assert "error" in get_order_status("1001", "0000")

def test_unknown_order_is_refused():
    assert "error" in get_order_status("9999", "4321")