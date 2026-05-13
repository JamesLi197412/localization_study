import json
import paho.mqtt.client as mqtt

from config import MQTT_TOPIC, CLIENT_ID, BROKER_HOST, BROKER_PORT
from data_store import store_message


def on_connect(client, userdata, flags, reason_code, properties=None):
    if reason_code == 0:
        print("Connected to MQTT broker.")
        client.subscribe(MQTT_TOPIC)
    else:
        print(f"Failed to connect, return code {reason_code}")

def on_message(client, userdata, message):
    try:
        payload_text = message.payload.decode("utf-8")
        parsed_message = json.loads(payload_text)
    except UnicodeDecodeError:
        return
    except json.JSONDecodeError:
        return

    if not isinstance(parsed_message, dict):
        print("Payload is not a JSON object")
        return

    store_message(parsed_message)

def create_mqtt_client():
    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id=CLIENT_ID,
    )

    client.on_connect = on_connect
    client.on_message = on_message

    return client

def connect_mqtt(client):
    client.connect(BROKER_HOST, BROKER_PORT, keepalive=60)