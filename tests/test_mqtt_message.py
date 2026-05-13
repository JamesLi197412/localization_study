# Pytest is a Python testing framework.
# Instead of manually running program and checking everything by eye, write small test functions.

# Why Pytest is useful for IoT scirpt
# Script will receive real-time BLE RSSI data. Real data can be messy.

# Without tests, script may work once in the lab but crash later.
# With test, each module can be tested.

"""Instead, test the smaller functions:

store_message()
on_message()
save_message_json()
append_measurement_csv()
load_measurements()
summarize_by_distance()
fit_path_loss_model()
predict_rssi()
estimate_distance_from_rssi()
update_plot()"""

import json
from unittest.mock import Mock

import ble_rssi_path_loss as app


def test_on_connect_success_subscribes():
    client = Mock()

    app.on_connect(
        client=client,
        userdata=None,
        flags=None,
        reason_code=0,
        properties=None,
    )

    client.subscribe.assert_called_once_with(app.MQTT_TOPIC)


def test_on_connect_failure_does_not_subscribe():
    client = Mock()

    app.on_connect(
        client=client,
        userdata=None,
        flags=None,
        reason_code=1,
        properties=None,
    )

    client.subscribe.assert_not_called()


def test_on_message_valid_json_payload():
    message = Mock()

    payload = {
        "gateway": "bt-loc3",
        "device_addr": "AA:BB",
        "rssi": -72,
        "unixTime": 123.0,
    }

    message.payload = json.dumps(payload).encode("utf-8")
    message.topic = "iot/ble/test"

    result = app.on_message(None, None, message)

    values = app.iot_data["AA:BB"]["bt-loc3"]

    assert result is True
    assert values["time"][-1] == 123.0
    assert values["rssi"][-1] == -72.0


def test_on_message_invalid_json_is_rejected():
    message = Mock()
    message.payload = b"{invalid json"
    message.topic = "iot/ble/test"

    result = app.on_message(None, None, message)

    assert result is False
    assert len(app.iot_data) == 0


def test_on_message_json_array_is_rejected():
    message = Mock()
    message.payload = json.dumps([1, 2, 3]).encode("utf-8")
    message.topic = "iot/ble/test"

    result = app.on_message(None, None, message)

    assert result is False
    assert len(app.iot_data) == 0


def test_on_message_json_null_is_rejected():
    message = Mock()
    message.payload = b"null"
    message.topic = "iot/ble/test"

    result = app.on_message(None, None, message)

    assert result is False
    assert len(app.iot_data) == 0