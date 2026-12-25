import argparse
import os

from .assistant import Assistant
from .controller import Controller
from .nurse_link import NurseLink
from .web import create_app


def main() -> None:
    parser = argparse.ArgumentParser(prog="digital_nurse", description="Bedside assistant")
    parser.add_argument("--simulate", action="store_true",
                        help="on-screen buttons and typed questions instead of GPIO and microphone")
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("--bed", type=int, default=int(os.environ.get("BED", "3")))
    parser.add_argument("--broker", default=os.environ.get("MQTT_BROKER"),
                        help="MQTT broker of the nurse station (optional)")
    args = parser.parse_args()

    voice = None
    if not args.simulate:
        from .voice import GoogleVoice
        voice = GoogleVoice()

    controller = Controller(Assistant(), NurseLink(args.broker, bed=args.bed), voice)

    if not args.simulate:
        from .buttons import connect
        buttons = connect(controller)  # noqa: F841  (must stay referenced)

    print(f"Patient screen: http://127.0.0.1:{args.port}  (answers: {controller.assistant.mode})")
    create_app(controller, args.simulate).run(host="127.0.0.1", port=args.port)


if __name__ == "__main__":
    main()
