import time
import threading
from collections import defaultdict, deque

from config import MAX_POINTS_PER_LINE, MEASUREMENT_JSON_FILES

iot_data = defaultdict(
    lambda: defaultdict(
        lambda: {
            "time": deque(maxlen=MAX_POINTS_PER_LINE),
            "rssi": deque(maxlen=MAX_POINTS_PER_LINE),
            "distance": deque(maxlen = MAX_POINTS_PER_LINE),
        }
    )
)

data_lock = threading.Lock()

def store_message(data):
    gateway = data.get("gateway")
    device_addr = data.get("device_addr")
    rssi = data.get("rssi")
    unix_time = data.get("unixTime", time.time())

    distance = float(MEASUREMENT_JSON_FILES[0][1])

    if gateway is None or device_addr is None or rssi is None:
        return False

    try:
        unix_time = float(unix_time)
        rssi = float(rssi)
    except (TypeError, ValueError):
        return False

    with data_lock:
        iot_data[device_addr][gateway]["time"].append(unix_time)
        iot_data[device_addr][gateway]["rssi"].append(rssi)
        iot_data[device_addr][gateway]["distance"].append(distance)

    return True


def get_data_snapshot():
    import copy

    with data_lock:
        return copy.deepcopy(iot_data)