import json

import data_store
from logging_io import save_message_json, load_measurements_from_json


def test_save_message_json_creates_file(tmp_path):
    data_store.store_message({
        "gateway": "bt-loc3",
        "device_addr": "AA:BB",
        "rssi": -60,
        "unixTime": 100,
    })

    output_file = tmp_path / "mqtt_test_log.json"

    save_message_json((str(output_file), 1.0))

    assert output_file.exists()


def test_save_message_json_content_is_correct(tmp_path):
    data_store.store_message({
        "gateway": "bt-loc3",
        "device_addr": "AA:BB",
        "rssi": -60,
        "unixTime": 100,
    })

    output_file = tmp_path / "mqtt_test_log.json"
    save_message_json((str(output_file), 1.0))

    saved = json.loads(output_file.read_text(encoding="utf-8"))

    assert saved["AA:BB"]["bt-loc3"]["time"] == [100.0]
    assert saved["AA:BB"]["bt-loc3"]["rssi"] == [-60.0]
    assert saved["AA:BB"]["bt-loc3"]["distance"] == [1.0]


def test_load_measurements_from_json_skips_invalid_rssi(tmp_path):
    input_file = tmp_path / "mqtt_test_log.json"
    input_file.write_text(
        json.dumps({
            "AA:BB": {
                "bt-loc3": {
                    "rssi": [-60, "bad", None, -70],
                }
            }
        }),
        encoding="utf-8",
    )

    distances, rssi_values = load_measurements_from_json(str(input_file), 2.5)

    assert list(distances) == [2.5, 2.5]
    assert list(rssi_values) == [-60.0, -70.0]
