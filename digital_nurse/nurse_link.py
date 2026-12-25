"""Tells the nurse station (the Nurse-Panel repository) about button presses over MQTT."""
import json

TOPIC = "button/pressed"


class NurseLink:
    """Publishes requests. With no broker configured it does nothing."""

    def __init__(self, broker: str | None, port: int = 1883, bed: int = 1):
        self.bed = bed
        self.client = None
        if not broker:
            return
        import paho.mqtt.client as mqtt

        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        # connect_async + loop_start keeps retrying, so the device starts even if the broker is down.
        self.client.connect_async(broker, port)
        self.client.loop_start()

    def send(self, need: str, active: bool) -> None:
        if self.client is None:
            return
        payload = json.dumps({"bed": self.bed, "need": need, "active": active})
        self.client.publish(TOPIC, payload, qos=1)
