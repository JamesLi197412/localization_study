import data_store
from config import MAX_POINTS_PER_LINE


def test_store_message_valid_data():
    data = {
        "gateway": "bt-loc3",
        "device_addr": "AA:BB:CC:DD:EE",
        "rssi": -65,
        "unixTime": 1000.0,
    }

    result = data_store.store_message(data)

    values = data_store.iot_data["AA:BB:CC:DD:EE"]["bt-loc3"]

    assert result is True
    assert list(values["time"]) == [1000.0]
    assert list(values["rssi"]) == [-65.0]
    assert list(values["distance"]) == [1.0]


def test_store_message_missing_gateway_is_rejected():
    data = {
        "device_addr": "AA:BB",
        "rssi": -70,
        "unixTime": 10,
    }

    result = data_store.store_message(data)

    assert result is False
    assert len(data_store.iot_data) == 0


def test_store_message_missing_device_addr_is_rejected():
    data = {
        "gateway": "bt-loc3",
        "rssi": -70,
        "unixTime": 10,
    }

    result = data_store.store_message(data)

    assert result is False
    assert len(data_store.iot_data) == 0


def test_store_message_missing_rssi_is_rejected():
    data = {
        "gateway": "bt-loc3",
        "device_addr": "AA:BB",
        "unixTime": 10,
    }

    result = data_store.store_message(data)

    assert result is False
    assert len(data_store.iot_data) == 0


def test_store_message_invalid_rssi_is_rejected():
    data = {
        "gateway": "bt-loc3",
        "device_addr": "AA:BB",
        "rssi": "bad-rssi",
        "unixTime": 10,
    }

    result = data_store.store_message(data)

    assert result is False
    assert len(data_store.iot_data) == 0


def test_store_message_numeric_string_is_accepted():
    data = {
        "gateway": "bt-loc3",
        "device_addr": "AA:BB",
        "rssi": "-66.5",
        "unixTime": "123.5",
    }

    result = data_store.store_message(data)

    values = data_store.iot_data["AA:BB"]["bt-loc3"]

    assert result is True
    assert values["time"][-1] == 123.5
    assert values["rssi"][-1] == -66.5


def test_store_message_uses_current_time_when_unix_time_missing(monkeypatch):
    monkeypatch.setattr(data_store.time, "time", lambda: 42.0)

    result = data_store.store_message({
        "gateway": "bt-loc3",
        "device_addr": "AA:BB",
        "rssi": -65,
    })

    values = data_store.iot_data["AA:BB"]["bt-loc3"]

    assert result is True
    assert values["time"][-1] == 42.0


def test_deque_keeps_only_latest_configured_points():
    device_addr = "AA:BB:CC"

    for i in range(MAX_POINTS_PER_LINE + 20):
        data_store.store_message({
            "gateway": "bt-loc3",
            "device_addr": device_addr,
            "rssi": -60,
            "unixTime": i,
        })

    values = data_store.iot_data[device_addr]["bt-loc3"]

    assert len(values["time"]) == MAX_POINTS_PER_LINE
    assert len(values["rssi"]) == MAX_POINTS_PER_LINE
    assert values["time"][0] == 20.0
    assert values["time"][-1] == float(MAX_POINTS_PER_LINE + 19)
