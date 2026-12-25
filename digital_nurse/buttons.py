"""The five physical buttons on the Raspberry Pi GPIO header."""
from .needs import NEEDS


def connect(controller) -> list:
    """Wire each button to the controller. Keep the returned list alive."""
    from gpiozero import Button

    buttons = []
    for need in NEEDS.values():
        button = Button(need.gpio, bounce_time=0.05)
        button.when_pressed = lambda key=need.key: controller.press(key)
        buttons.append(button)
    return buttons
