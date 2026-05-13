import json
import ble_rssi_path_loss as app


def test_store_message_valid_data():
    data = {
        "gateway": "bt-loc3",
        "device_addr": "AA:BB:CC:DD:EE",
        "rssi": -65,
        "unixTime": 1000.0,
    }

    result = app.store_message(data)

    values = app.iot_data["AA:BB:CC:DD:EE"]["bt-loc3"]

    assert result is True
    assert list(values["time"]) == [1000.0]
    assert list(values["rssi"]) == [-65.0]


def test_store_message_missing_gateway_is_rejected():
    data = {
        "device_addr": "AA:BB",
        "rssi": -70,
        "unixTime": 10,
    }

    result = app.store_message(data)

    assert result is False
    assert len(app.iot_data) == 0


def test_store_message_missing_device_addr_is_rejected():
    data = {
        "gateway": "bt-loc3",
        "rssi": -70,
        "unixTime": 10,
    }

    result = app.store_message(data)

    assert result is False
    assert len(app.iot_data) == 0


def test_store_message_missing_rssi_is_rejected():
    data = {
        "gateway": "bt-loc3",
        "device_addr": "AA:BB",
        "unixTime": 10,
    }

    result = app.store_message(data)

    assert result is False
    assert len(app.iot_data) == 0


def test_store_message_invalid_rssi_is_rejected():
    data = {
        "gateway": "bt-loc3",
        "device_addr": "AA:BB",
        "rssi": "bad-rssi",
        "unixTime": 10,
    }

    result = app.store_message(data)

    assert result is False
    assert len(app.iot_data) == 0


def test_store_message_numeric_string_is_accepted():
    data = {
        "gateway": "bt-loc3",
        "device_addr": "AA:BB",
        "rssi": "-66.5",
        "unixTime": "123.5",
    }

    result = app.store_message(data)

    values = app.iot_data["AA:BB"]["bt-loc3"]

    assert result is True
    assert values["time"][-1] == 123.5
    assert values["rssi"][-1] == -66.5


def test_store_message_filters_target_device():
    app.TARGET_DEVICE_ADDR = "TARGET_DEVICE"

    wrong_device_data = {
        "gateway": "bt-loc3",
        "device_addr": "OTHER_DEVICE",
        "rssi": -70,
        "unixTime": 10,
    }

    result = app.store_message(wrong_device_data)

    assert result is False
    assert len(app.iot_data) == 0


def test_deque_keeps_only_latest_100_points():
    device_addr = "AA:BB:CC"

    for i in range(120):
        app.store_message({
            "gateway": "bt-loc3",
            "device_addr": device_addr,
            "rssi": -60,
            "unixTime": i,
        })

    values = app.iot_data[device_addr]["bt-loc3"]

    assert len(values["time"]) == app.MAX_POINTS_PER_LINE
    assert len(values["rssi"]) == app.MAX_POINTS_PER_LINE
    assert values["time"][0] == 20.0
    assert values["time"][-1] == 119.0