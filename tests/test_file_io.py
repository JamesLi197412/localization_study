import csv
import json

import ble_rssi_path_loss as app


def test_save_message_json_creates_file(tmp_path):
    app.store_message({
        "gateway": "bt-loc3",
        "device_addr": "AA:BB",
        "rssi": -60,
        "unixTime": 100,
    })

    output_file = tmp_path / "mqtt_test_log.json"

    app.save_message_json(filename=str(output_file))

    assert output_file.exists()


def test_save_message_json_content_is_correct(tmp_path):
    app.store_message({
        "gateway": "bt-loc3",
        "device_addr": "AA:BB",
        "rssi": -60,
        "unixTime": 100,
    })

    output_file = tmp_path / "mqtt_test_log.json"
    app.save_message_json(filename=str(output_file))

    with open(output_file, "r", encoding="utf-8") as f:
        saved = json.load(f)

    assert saved["AA:BB"]["bt-loc3"]["time"] == [100.0]
    assert saved["AA:BB"]["bt-loc3"]["rssi"] == [-60.0]


def test_append_measurement_csv_creates_file(tmp_path):
    output_file = tmp_path / "measurements.csv"

    app.append_measurement_csv(
        filename=str(output_file),
        timestamp=1000.0,
        device_addr="AA:BB",
        gateway="bt-loc3",
        rssi=-65,
        distance_m=2.0,
    )

    assert output_file.exists()

    with open(output_file, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 1
    assert rows[0]["device_addr"] == "AA:BB"
    assert rows[0]["gateway"] == "bt-loc3"
    assert float(rows[0]["rssi"]) == -65.0
    assert float(rows[0]["distance_m"]) == 2.0


def test_store_message_appends_csv_when_distance_is_set(tmp_path, monkeypatch):
    output_file = tmp_path / "path_loss.csv"

    monkeypatch.setattr(app, "RAW_CSV_FILE", str(output_file))
    monkeypatch.setattr(app, "CURRENT_DISTANCE_M", 3.0)

    result = app.store_message({
        "gateway": "bt-loc3",
        "device_addr": "AA:BB",
        "rssi": -70,
        "unixTime": 123.0,
    })

    assert result is True
    assert output_file.exists()

    with open(output_file, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 1
    assert float(rows[0]["distance_m"]) == 3.0
    assert float(rows[0]["rssi"]) == -70.0