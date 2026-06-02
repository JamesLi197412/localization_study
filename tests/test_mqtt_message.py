import importlib
import json
import sys
import types


def import_mqtt_client_with_fake_paho(monkeypatch):
    fake_mqtt = types.SimpleNamespace()
    fake_mqtt.CallbackAPIVersion = types.SimpleNamespace(VERSION2="VERSION2")

    class FakeClient:
        def __init__(self, *args, **kwargs):
            self.args = args
            self.kwargs = kwargs
            self.on_connect = None
            self.on_message = None
            self.subscribed_topics = []

        def subscribe(self, topic):
            self.subscribed_topics.append(topic)

    fake_mqtt.Client = FakeClient

    paho_module = types.ModuleType("paho")
    paho_mqtt_module = types.ModuleType("paho.mqtt")
    paho_mqtt_module.client = fake_mqtt
    paho_module.mqtt = paho_mqtt_module

    monkeypatch.setitem(sys.modules, "paho", paho_module)
    monkeypatch.setitem(sys.modules, "paho.mqtt", paho_mqtt_module)
    monkeypatch.setitem(sys.modules, "paho.mqtt.client", fake_mqtt)
    sys.modules.pop("mqtt_client", None)

    return importlib.import_module("mqtt_client")


def test_on_connect_success_subscribes(monkeypatch):
    mqtt_client = import_mqtt_client_with_fake_paho(monkeypatch)
    client = mqtt_client.create_mqtt_client()

    mqtt_client.on_connect(
        client=client,
        userdata=None,
        flags=None,
        reason_code=0,
        properties=None,
    )

    assert client.subscribed_topics == [mqtt_client.MQTT_TOPIC]


def test_on_connect_failure_does_not_subscribe(monkeypatch):
    mqtt_client = import_mqtt_client_with_fake_paho(monkeypatch)
    client = mqtt_client.create_mqtt_client()

    mqtt_client.on_connect(
        client=client,
        userdata=None,
        flags=None,
        reason_code=1,
        properties=None,
    )

    assert client.subscribed_topics == []


def test_on_message_valid_json_payload_is_stored(monkeypatch):
    mqtt_client = import_mqtt_client_with_fake_paho(monkeypatch)
    stored = []
    monkeypatch.setattr(mqtt_client, "store_message", stored.append)

    payload = {
        "gateway": "bt-loc3",
        "device_addr": "AA:BB",
        "rssi": -72,
        "unixTime": 123.0,
    }
    message = types.SimpleNamespace(payload=json.dumps(payload).encode("utf-8"))

    mqtt_client.on_message(None, None, message)

    assert stored == [payload]


def test_on_message_invalid_json_is_ignored(monkeypatch):
    mqtt_client = import_mqtt_client_with_fake_paho(monkeypatch)
    stored = []
    monkeypatch.setattr(mqtt_client, "store_message", stored.append)
    message = types.SimpleNamespace(payload=b"{invalid json")

    mqtt_client.on_message(None, None, message)

    assert stored == []


def test_on_message_json_array_is_ignored(monkeypatch):
    mqtt_client = import_mqtt_client_with_fake_paho(monkeypatch)
    stored = []
    monkeypatch.setattr(mqtt_client, "store_message", stored.append)
    message = types.SimpleNamespace(payload=json.dumps([1, 2, 3]).encode("utf-8"))

    mqtt_client.on_message(None, None, message)

    assert stored == []
