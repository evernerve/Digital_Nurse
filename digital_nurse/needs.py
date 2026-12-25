"""The five bedside buttons.

GPIO numbers (BCM) and colours come from the 2024 prototype.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Need:
    key: str
    label: str
    gpio: int
    color: str
    greeting: str
    focus: str  # extra instruction for the language model


NEEDS = {
    need.key: need
    for need in (
        Need("chat", "Chat", 2, "#1f7a4d", "I'm listening. What would you like to talk about?",
             "The patient wants to talk. If they feel lonely, be warm and ask about them."),
        Need("pain", "Pain", 4, "#b4561b", "Where does it hurt?",
             "The patient pressed the pain button. Never advise on medication; offer to call a nurse."),
        Need("drink", "Drink", 3, "#2257a8", "What would you like to drink?",
             "The patient pressed the drink button. A nurse brings drinks."),
        Need("schedule", "Schedule", 17, "#8a6d0b", "What would you like to know about today?",
             "The patient is asking about today's schedule."),
        Need("orientation", "Directions", 19, "#6a3d9a", "Where would you like to go?",
             "The patient is asking where something is in the building."),
    )
}
