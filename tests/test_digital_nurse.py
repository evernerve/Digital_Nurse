import threading

import pytest
import requests

from digital_nurse.assistant import WARD, Assistant, scripted_answer
from digital_nurse.controller import IDLE_TEXT, Controller
from digital_nurse.needs import NEEDS
from digital_nurse.web import create_app


class FakeLink:
    def __init__(self):
        self.sent = []

    def send(self, need, active):
        self.sent.append((need, active))


def make(voice=None, api_key=""):
    link = FakeLink()
    return Controller(Assistant(api_key=api_key), link, voice), link


def test_buttons_have_distinct_pins():
    assert len({need.gpio for need in NEEDS.values()}) == len(NEEDS) == 5


@pytest.mark.parametrize("question, expected", [
    ("When is the doctor coming?", "surgery"),
    ("What is for dinner?", "chicken"),
    ("Where is the cafeteria?", "ground floor"),
    ("Where is the Emergency Room?", "west side"),
    ("I am thirsty", "nurse"),
])
def test_scripted_answers(question, expected):
    assert expected in scripted_answer(question)


def test_scripted_fallback_matches_whole_words():
    assert scripted_answer("syllable") == WARD["fallback"]  # contains "lab"


def test_press_starts_and_second_press_ends():
    controller, link = make()
    controller.press("pain")
    assert controller.state()["need"] == "pain"
    controller.press("pain")
    assert controller.state()["text"] == IDLE_TEXT
    assert link.sent == [("pain", True), ("pain", False)]


def test_switching_buttons_clears_the_previous_request():
    controller, link = make()
    controller.press("drink")
    controller.press("chat")
    assert link.sent == [("drink", True), ("drink", False), ("chat", True)]


def test_ask_needs_an_active_button():
    controller, _ = make()
    assert controller.ask("hello") is None


def test_late_answer_is_dropped():
    controller, _ = make()
    controller.press("chat")
    controller.assistant.answer = lambda *_: controller.press("chat") or "too late"
    assert controller.ask("hello") is None
    assert controller.state()["text"] == IDLE_TEXT


def test_openai_request_and_history(monkeypatch):
    seen = []

    class Reply:
        def raise_for_status(self):
            pass

        def json(self):
            return {"choices": [{"message": {"content": " Hi there. "}}]}

    monkeypatch.setattr(requests, "post", lambda url, **kw: seen.append(kw["json"]) or Reply())
    assistant = Assistant(api_key="test-key")
    assert assistant.answer("one", NEEDS["chat"]) == "Hi there."
    assistant.answer("two", NEEDS["chat"])
    assert [m["role"] for m in seen[1]["messages"]] == ["system", "user", "assistant", "user"]


def test_openai_failure_is_reported_politely(monkeypatch):
    def fail(*args, **kwargs):
        raise requests.ConnectionError

    monkeypatch.setattr(requests, "post", fail)
    assert "nurse" in Assistant(api_key="test-key").answer("hi", NEEDS["chat"])


def test_voice_loop_speaks_the_answer():
    spoken, done = [], threading.Event()

    class FakeVoice:
        def listen(self):
            return "what is for dinner"

        def say(self, text):
            spoken.append(text)
            if "chicken" in text:
                controller.press("chat")
                done.set()

    controller, _ = make(voice=FakeVoice())
    controller.press("chat")
    assert done.wait(2)
    assert spoken[0] == NEEDS["chat"].greeting


def test_web_simulation_endpoints():
    client = create_app(make()[0], simulate=True).test_client()
    assert b"Digital Nurse" in client.get("/").data
    assert client.post("/api/ask", json={"text": "hi"}).status_code == 409
    assert client.post("/api/press/nope").status_code == 404
    client.post("/api/press/schedule")
    assert "surgery" in client.post("/api/ask", json={"text": "doctor?"}).json["text"]


def test_hardware_mode_has_no_press_endpoint():
    client = create_app(make()[0], simulate=False).test_client()
    assert client.post("/api/press/pain").status_code == 404
