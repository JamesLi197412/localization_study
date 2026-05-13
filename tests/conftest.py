import pytest
import mqtt_receiver as app


@pytest.fixture(autouse=True)
def reset_global_state():
    """
    Run before and after every test.

    Why:
    Your script uses global iot_data.
    Without cleanup, one test can affect another test.
    """
    app.iot_data.clear()
    app.CURRENT_DISTANCE_M = None
    app.TARGET_DEVICE_ADDR = None

    yield

    app.iot_data.clear()
    app.CURRENT_DISTANCE_M = None
    app.TARGET_DEVICE_ADDR = None