import json
import random
import time
import socket
from datetime import datetime

import paho.mqtt.client as mqtt


BROKER_HOST = "127.0.0.1"
BROKER_PORT = 1883

CLIENT_ID = "python-fake-iot-publisher"
BASE_TOPIC = "iot/ble"

GATEWAYS = ["bt-loc1", "bt-loc2", "bt-loc3", "bt-loc4"]

DEVICES = [
    "78:C0:D0:7A:05:81",
    "6E:4B:87:01:BA:96",
    "64:E8:33:09:71:25",
    "47:F3:E3:DF:1C:EB",
    "15:EA:ED:5E:43:F1",
    "5F:2B:B6:87:E9:05",
    "D2:DD:6D:CA:FC:74",
    "78:4B:E7:62:DA:AB",
]


def check_broker(host, port):
    try:
        with socket.create_connection((host, port), timeout=3):
            return True
    except OSError:
        return False


def generate_iot_package():
    now = datetime.now()

    return {
        "gateway": random.choice(GATEWAYS),
        "device_addr": random.choice(DEVICES),
        "rssi": random.randint(-90, -45),
        "tx_power": random.choice([None, None, None, 0, 4, 7, 12]),
        "time": now.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
        "unixTime": time.time(),
    }


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("[CONNECTED] Fake publisher connected to MQTT broker.")
    else:
        print(f"[ERROR] MQTT connection failed. Return code: {rc}")


def main():
    if not check_broker(BROKER_HOST, BROKER_PORT):
        print("[ERROR] Cannot connect to MQTT broker.")
        print(f"[DETAIL] Broker address: {BROKER_HOST}:{BROKER_PORT}")
        print()
        print("Possible reasons:")
        print("1. Mosquitto broker is not running.")
        print("2. Port 1883 is wrong.")
        print("3. If using VM/Docker, localhost points to the VM/container, not your host computer.")
        print()
        print("Try this first:")
        print("    mosquitto -v")
        print()
        print("Then run this publisher again.")
        return

    client = mqtt.Client(client_id=CLIENT_ID)
    client.on_connect = on_connect

    client.connect(BROKER_HOST, BROKER_PORT, keepalive=60)
    client.loop_start()

    print("[STARTED] Fake IoT publisher running.")
    print("[INFO] Press Ctrl+C to stop.\n")

    try:
        while True:
            package = generate_iot_package()

            gateway = package["gateway"]
            topic = f"{BASE_TOPIC}/{gateway}"
            payload = json.dumps(package)

            result = client.publish(topic, payload=payload, qos=0, retain=False)

            if result.rc == mqtt.MQTT_ERR_SUCCESS:
                print(f"[TX] {topic} -> {payload}")
            else:
                print(f"[ERROR] Publish failed. Result code: {result.rc}")

            time.sleep(0.5)

    except KeyboardInterrupt:
        print("\n[STOPPING] Fake publisher stopped.")

    finally:
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()