"""Turns a patient's question into a short answer.

With OPENAI_API_KEY set, answers come from the OpenAI API. Without it, a small
offline matcher returns the fixed ward answers, so the device can be tried out
with no account. The offline mode is not a language model.
"""
import json
import os
import re
from pathlib import Path

import requests

from .needs import Need

WARD = json.loads((Path(__file__).parent / "ward.json").read_text(encoding="utf-8"))
MODEL = os.environ.get("OPENAI_MODEL", "gpt-5.6-luna")
HISTORY_LIMIT = 10  # messages kept for context


def scripted_answer(question: str) -> str:
    text = question.lower()
    for entry in WARD["answers"]:
        if any(re.search(rf"\b{re.escape(word)}\b", text) for word in entry["keywords"]):
            return entry["answer"]
    return WARD["fallback"]


def system_prompt(need: Need) -> str:
    facts = "\n".join(f"- {entry['answer']}" for entry in WARD["answers"])
    return (
        "You are an information device at a hospital bed. Keep answers very short and concrete. "
        "Never give medical advice; offer to call a nurse instead. "
        f"If a question makes no sense, say: {WARD['fallback']}\n"
        f"{WARD['patient_context']}\n{need.focus}\n"
        f"Ward information you may use:\n{facts}"
    )


class Assistant:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key if api_key is not None else os.environ.get("OPENAI_API_KEY")
        self.history: list[dict] = []

    @property
    def mode(self) -> str:
        return "openai" if self.api_key else "scripted"

    def reset(self) -> None:
        self.history = []

    def answer(self, question: str, need: Need) -> str:
        if not self.api_key:
            return scripted_answer(question)
        history = self.history
        messages = [{"role": "system", "content": system_prompt(need)}, *history,
                    {"role": "user", "content": question}]
        try:
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={"model": MODEL, "messages": messages},
                timeout=30,
            )
            response.raise_for_status()
            reply = response.json()["choices"][0]["message"]["content"].strip()
        except (requests.RequestException, KeyError, ValueError) as error:
            print(f"Language model request failed: {type(error).__name__}")
            return "Sorry, I cannot answer right now. A nurse can help you."
        if self.history is history:  # not reset while we were waiting
            self.history = (history + [{"role": "user", "content": question},
                                       {"role": "assistant", "content": reply}])[-HISTORY_LIMIT:]
        return reply
