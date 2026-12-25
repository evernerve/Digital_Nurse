"""What the device is doing: which button is active and what the screen shows.

One button press starts a conversation; pressing the same button again ends it,
as in the 2024 prototype.
"""
import threading

from .needs import NEEDS

IDLE_TEXT = "Hello! :)"


class Controller:
    def __init__(self, assistant, nurse_link, voice=None):
        self.assistant = assistant
        self.nurse_link = nurse_link
        self.voice = voice  # None on a laptop: questions are typed instead
        self._lock = threading.Lock()
        self._session = 0  # changes on every press; late results from old sessions are dropped
        self.need = None
        self.heard = ""
        self.text = IDLE_TEXT
        self.status = "idle"

    def state(self) -> dict:
        with self._lock:
            need = NEEDS[self.need] if self.need else None
            return {
                "need": self.need,
                "label": need.label if need else None,
                "color": need.color if need else None,
                "heard": self.heard,
                "text": self.text,
                "status": self.status,
                "mode": self.assistant.mode,
                "microphone": self.voice is not None,
            }

    def press(self, key: str) -> None:
        need = NEEDS[key]
        with self._lock:
            previous = self.need
            self._session += 1
            session = self._session
            self.assistant.reset()
            self.heard = ""
            if previous == key:
                self.need, self.text, self.status = None, IDLE_TEXT, "idle"
            else:
                self.need, self.text, self.status = key, need.greeting, "listening"
        if previous:
            self.nurse_link.send(previous, active=False)
        if previous != key:
            self.nurse_link.send(key, active=True)
            if self.voice:
                threading.Thread(target=self._converse, args=(session, need.greeting), daemon=True).start()

    def ask(self, question: str, session: int | None = None) -> str | None:
        """Answer one question in the current session. Returns None if no session is active."""
        question = question.strip()
        with self._lock:
            if not self.need or not question or session not in (None, self._session):
                return None
            session, need = self._session, NEEDS[self.need]
            self.heard, self.status = question, "thinking"
        reply = self.assistant.answer(question, need)
        with self._lock:
            if session != self._session:
                return None
            self.text, self.status = reply, "listening"
        return reply

    def _converse(self, session: int, greeting: str) -> None:
        try:
            self.voice.say(greeting)
            while session == self._session:
                question = self.voice.listen()
                if session != self._session or not question:
                    continue
                reply = self.ask(question, session)
                if reply:
                    self.voice.say(reply)
        except Exception as error:  # keep the screen and buttons alive if audio fails
            print(f"Voice stopped: {type(error).__name__}: {error}")
            with self._lock:
                if session == self._session:
                    self.text, self.status = "Voice is not available. A nurse can help you.", "error"
