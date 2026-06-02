import json
import sys
import types
import importlib


def install_fake_paho(monkeypatch):
    fake_mqtt = types.SimpleNamespace()
    fake_mqtt.CallbackAPIVersion = types.SimpleNamespace(VERSION2="VERSION2")

    class FakeClient:
        def __init__(self, *args, **kwargs):
            self.args = args
            self.kwargs = kwargs
            self.on_connect = None
            self.on_message = None
            self.subscribed_topics = []
            self.connected_to = None

        def subscribe(self, topic):
            self.subscribed_topics.append(topic)

        def connect(self, host, port, keepalive):
            self.connected_to = (host, port, keepalive)

    fake_mqtt.Client = FakeClient

    paho_module = types.ModuleType("paho")
    paho_mqtt_module = types.ModuleType("paho.mqtt")
    paho_mqtt_client_module = fake_mqtt

    monkeypatch.setitem(sys.modules, "paho", paho_module)
    monkeypatch.setitem(sys.modules, "paho.mqtt", paho_mqtt_module)
    monkeypatch.setitem(sys.modules, "paho.mqtt.client", paho_mqtt_client_module)

    return fake_mqtt


def import_mqtt_client_with_fake_paho(monkeypatch):
    install_fake_paho(monkeypatch)
    sys.modules.pop("mqtt_client", None)
    return importlib.import_module("mqtt_client")


def test_on_message_stores_valid_json(monkeypatch):
    mqtt_client = import_mqtt_client_with_fake_paho(monkeypatch)
    stored = []
    monkeypatch.setattr(mqtt_client, "store_message", stored.append)

    message = types.SimpleNamespace(payload=json.dumps({"gateway": "gw"}).encode("utf-8"))

    mqtt_client.on_message(client=None, userdata=None, message=message)

    assert stored == [{"gateway": "gw"}]


def test_on_message_ignores_invalid_json(monkeypatch):
    mqtt_client = import_mqtt_client_with_fake_paho(monkeypatch)
    stored = []
    monkeypatch.setattr(mqtt_client, "store_message", stored.append)

    message = types.SimpleNamespace(payload=b"not-json")

    mqtt_client.on_message(client=None, userdata=None, message=message)

    assert stored == []


def test_create_mqtt_client_registers_callbacks(monkeypatch):
    mqtt_client = import_mqtt_client_with_fake_paho(monkeypatch)

    client = mqtt_client.create_mqtt_client()

    assert client.on_connect is mqtt_client.on_connect
    assert client.on_message is mqtt_client.on_message


def test_connect_mqtt_uses_config_values(monkeypatch):
    mqtt_client = import_mqtt_client_with_fake_paho(monkeypatch)
    client = mqtt_client.create_mqtt_client()

    mqtt_client.connect_mqtt(client)

    assert client.connected_to == (mqtt_client.BROKER_HOST, mqtt_client.BROKER_PORT, 60)
