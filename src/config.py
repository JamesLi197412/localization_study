MAX_POINTS_PER_LINE = 200
SAVE_EVERY_N_MESSAGES = 20

MEASUREMENT_JSON_FILES = [
    ("mqtt_data_log.json", 1.0),
]

# MQTT local configuration for test
BROKER_HOST = "127.0.0.1"
BROKER_PORT = 1883
MQTT_TOPIC = "iot/ble/#"
CLIENT_ID = "python-iot-backend-subscriber"

CURRENT_DISTANCE_M = None

TARGET_DEVICE_ADDR = []
TARGET_GATEWAY = ["bt-loc3","bt-loc4"]

"""
# MQTT broker setting on campus
BROKER_HOST="like207.like.e-technik.uni-erlangen.de"
MQTT_TOPIC = "bt-loc/#"  #to subscribe to multiple topics at once
"""

