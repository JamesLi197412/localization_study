import json
import numpy as np

from data_store import iot_data, data_lock


def save_message_json(file_dist):
    filename = file_dist[0]

    with data_lock:
        normal_dict = {}

        for device_addr, gateways in iot_data.items():
            normal_dict[device_addr] = {}

            for gateway, values in gateways.items():
                normal_dict[device_addr][gateway] = {
                    "time": list(values["time"]),
                    "rssi": list(values["rssi"]),
                    "distance": list(values["distance"]),
                }

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(normal_dict, f, indent=2)


def load_measurements_from_json(
    filename,
    distance_m,
    target_gateway=None,
    target_device_addr=None,
):
    """
    {
        "device_addr": {
            "gateway": {
                "time": [...],
                "rssi": [...]
            }
        }
    }

    """

    if distance_m <= 0:
        raise ValueError("distance_m must be greater than 0 for path-loss fitting.")

    distances = []
    rssi_values = []

    with open(filename, "r", encoding="utf-8") as f:
        data = json.load(f)

    for device_addr, gateways in data.items():
        if target_device_addr is not None and device_addr != target_device_addr:
            continue

        for gateway, values in gateways.items():
            if target_gateway is not None and gateway != target_gateway:
                continue

            rssi_list = values.get("rssi", [])

            for rssi in rssi_list:
                try:
                    rssi = float(rssi)
                except (TypeError, ValueError):
                    continue

                distances.append(float(distance_m))
                rssi_values.append(rssi)

    return np.array(distances), np.array(rssi_values)


def load_measurements_from_json_files(
    measurement_files,
    target_gateway=None,
    target_device_addr=None,
):
    """
    Load multiple JSON measurement files.

    Example:
    measurement_files = [
        ("mqtt_data_log_1m.json", 1.0),
        ("mqtt_data_log_2m.json", 2.0),
        ("mqtt_data_log_3m.json", 3.0),
    ]
    """

    all_distances = []
    all_rssi_values = []

    for filename, distance_m in measurement_files:
        distances, rssi_values = load_measurements_from_json(
            filename=filename,
            distance_m=distance_m,
            target_gateway=target_gateway,
            target_device_addr=target_device_addr,
        )

        if len(distances) == 0:
            print(f"Warning: no valid samples loaded from {filename}")
            continue

        all_distances.append(distances)
        all_rssi_values.append(rssi_values)

    if not all_distances:
        return np.array([]), np.array([])

    return np.concatenate(all_distances), np.concatenate(all_rssi_values)