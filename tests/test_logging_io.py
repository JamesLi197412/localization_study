import json
import numpy as np
import pytest

import data_store
from logging_io import (
    save_message_json,
    load_measurements_from_json,
    load_measurements_from_json_files,
)


def test_save_message_json_writes_serializable_structure(tmp_path):
    data_store.store_message({
        "gateway": "bt-loc1",
        "device_addr": "AA:BB",
        "rssi": -65,
        "unixTime": 10,
    })
    output = tmp_path / "mqtt_log.json"

    save_message_json((str(output), 1.0))

    saved = json.loads(output.read_text(encoding="utf-8"))
    assert saved == {
        "AA:BB": {
            "bt-loc1": {
                "time": [10.0],
                "rssi": [-65.0],
                "distance": [1.0],
            }
        }
    }


def test_load_measurements_from_json_filters_invalid_rssi(tmp_path):
    input_file = tmp_path / "measurements.json"
    input_file.write_text(json.dumps({
        "dev1": {"bt-loc1": {"rssi": [-60, "bad", None, -70]}},
    }), encoding="utf-8")

    distances, rssi_values = load_measurements_from_json(str(input_file), distance_m=3.0)

    np.testing.assert_array_equal(distances, np.array([3.0, 3.0]))
    np.testing.assert_array_equal(rssi_values, np.array([-60.0, -70.0]))


def test_load_measurements_from_json_filters_gateway_and_device(tmp_path):
    input_file = tmp_path / "measurements.json"
    input_file.write_text(json.dumps({
        "dev1": {
            "bt-loc1": {"rssi": [-60]},
            "bt-loc2": {"rssi": [-70]},
        },
        "dev2": {"bt-loc1": {"rssi": [-80]}},
    }), encoding="utf-8")

    distances, rssi_values = load_measurements_from_json(
        str(input_file),
        distance_m=2.0,
        target_gateway="bt-loc1",
        target_device_addr="dev1",
    )

    np.testing.assert_array_equal(distances, np.array([2.0]))
    np.testing.assert_array_equal(rssi_values, np.array([-60.0]))


def test_load_measurements_from_json_rejects_non_positive_distance(tmp_path):
    input_file = tmp_path / "measurements.json"
    input_file.write_text("{}", encoding="utf-8")

    with pytest.raises(ValueError, match="distance_m must be greater than 0"):
        load_measurements_from_json(str(input_file), distance_m=0)


def test_load_measurements_from_json_files_concatenates_multiple_files(tmp_path):
    file_1 = tmp_path / "d1.json"
    file_2 = tmp_path / "d2.json"
    file_1.write_text(json.dumps({"dev": {"gw": {"rssi": [-50, -51]}}}), encoding="utf-8")
    file_2.write_text(json.dumps({"dev": {"gw": {"rssi": [-60]}}}), encoding="utf-8")

    distances, rssi_values = load_measurements_from_json_files([
        (str(file_1), 1.0),
        (str(file_2), 2.0),
    ])

    np.testing.assert_array_equal(distances, np.array([1.0, 1.0, 2.0]))
    np.testing.assert_array_equal(rssi_values, np.array([-50.0, -51.0, -60.0]))
