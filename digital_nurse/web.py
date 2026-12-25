"""The patient screen, served to a browser (on the Pi: Chromium in kiosk mode)."""
from flask import Flask, jsonify, render_template, request

from .needs import NEEDS


def create_app(controller, simulate: bool) -> Flask:
    app = Flask(__name__)

    @app.get("/")
    def screen():
        return render_template("screen.html", needs=NEEDS.values(), simulate=simulate)

    @app.get("/api/state")
    def state():
        return jsonify(controller.state())

    if simulate:  # stand-ins for the buttons and microphone
        @app.post("/api/press/<key>")
        def press(key):
            if key not in NEEDS:
                return jsonify(error="unknown button"), 404
            controller.press(key)
            return jsonify(controller.state())

        @app.post("/api/ask")
        def ask():
            body = request.get_json(silent=True) or {}
            if controller.ask(str(body.get("text", ""))[:500]) is None:
                return jsonify(error="press a button first, then ask a question"), 409
            return jsonify(controller.state())

    return app
