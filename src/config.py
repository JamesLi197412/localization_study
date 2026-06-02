MAX_POINTS_PER_LINE = 200
SAVE_EVERY_N_MESSAGES = 20

MEASUREMENT_JSON_FILES = [
    ("mqtt_data_log.json", 1.0),
]

# Exercise 3 -- Path Loss
CALIBRATION_FILE = "../path_loss_measurement/calibration_3m.csv"
WALK_FILE = "../path_loss_measurement/walk.csv"

TARGET_MAC_CAL = "2E:53:1E:31:36:9A"
TARGET_MAC_WALK = "13:22:A2:DC:DC:38"

CAL_START = 20.0
CAL_END = 60.0

WALK_START_TIME = 17.0
WALK_END_TIME = 65.0
WALK_START_DISTANCE = 0.1
WALK_END_DISTANCE = 6.0

##  MQTT local configuration for test
BROKER_HOST = "127.0.0.1"
#BROKER_HOST="like207.like.e-technik.uni-erlangen.de"
BROKER_PORT = 1883
MQTT_TOPIC = "iot/ble/#"
#MQTT_TOPIC = "bt-loc/#"  #to subscribe to multiple topics at once
#CLIENT_ID = "python-iot-backend-subscriber"

TARGET_DEVICE_ADDR = []
TARGET_GATEWAY = ["bt-loc3","bt-loc4"]

# Exercise 2D Localization
D0 = 3.0
RSSI_D0 = -65.03
PATH_LOSS_N = 2.24
TIME_BIN_SIZE = 1.0

# Room Plan
BEACON_MAP = {
    "bt-loc4": (0.0, 0.0),
    "bt-loc3": (12.0, 9.9),
    "bt-loc2": (12.0, 17.3)
}

BEACON_COLORS = {
    "bt-loc4": "red",
    "bt-loc3": "blue",
    "bt-loc2": "green",
}

TARGET_MACS = {
    "pos1": ["06:c8:d3:b7:49:8a"],
    "pos2": ["14:cb:bd:82:4f:ba", "33:74:4b:86:c0:7c"],
    "pos3": ["33:74:4b:86:c0:7c", "1a:34:4b:fd:9b:88", "39:95:1b:6c:e5:8a", "36:b5:83:77:cd:65", "04:d0:30:8b:ae:6e"],
    "pos4":["1c:17:75:58:2f:b6", "31:b6:3d:79:92:76"],
    "pos5": ["31:b6:3d:79:92:76", "2c:c2:61:49:77:3d", "0a:b2:b3:02:4e:86"],
    "walk": ["0a:b2:b3:02:4e:86", "25:6b:72:07:81:a0", "0c:67:40:38:b6:ab"]
}

TARGET_MACS_POS5 = [
    "31:b6:3d:79:92:76",
    "2c:c2:61:49:77:3d",
    "0a:b2:b3:02:4e:86",
]

DATASETS = {
    "pos1": ("../2dlocalization/2dloc_pos1.csv", ["06:c8:d3:b7:49:8a"]),
    "pos2": ("../2dlocalization/2dloc_pos2.csv", ["14:cb:bd:82:4f:ba", "33:74:4b:86:c0:7c"]),
    "pos3": ("../2dlocalization/2dloc_pos3.csv", ["33:74:4b:86:c0:7c", "1a:34:4b:fd:9b:88", "39:95:1b:6c:e5:8a",
                                  "36:b5:83:77:cd:65", "04:d0:30:8b:ae:6e"]),
    "pos4": ("../2dlocalization/2dloc_pos4.csv", ["1c:17:75:58:2f:b6", "31:b6:3d:79:92:76"]),
    "pos5": ("../2dlocalization/2dloc_pos5.csv", ["31:b6:3d:79:92:76", "2c:c2:61:49:77:3d", "0a:b2:b3:02:4e:86"]),
    "walk": ("../2dlocalization/2dloc_walk.csv", ["0a:b2:b3:02:4e:86", "25:6b:72:07:81:a0", "0c:67:40:38:b6:ab"]),
}




