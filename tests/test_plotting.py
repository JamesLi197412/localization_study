import ble_rssi_path_loss as app


def test_update_plot_empty_data_does_not_crash():
    fig, axes = app.update_plot(None)

    assert fig is not None
    assert axes is not None


def test_update_plot_with_valid_data_does_not_crash():
    app.store_message({
        "gateway": "bt-loc3",
        "device_addr": "AA:BB",
        "rssi": -60,
        "unixTime": 100,
    })

    fig, axes = app.update_plot(None)

    assert fig is not None
    assert axes is not None


def test_update_plot_with_unknown_gateway_does_not_crash():
    app.store_message({
        "gateway": "unknown-gateway",
        "device_addr": "AA:BB",
        "rssi": -60,
        "unixTime": 100,
    })

    fig, axes = app.update_plot(None)

    assert fig is not None
    assert axes is not None


def test_update_plot_sets_gateway_titles():
    fig, axes = app.update_plot(None)

    assert axes[0, 0].get_title() == "bt-loc1"
    assert axes[0, 1].get_title() == "bt-loc2"
    assert axes[1, 0].get_title() == "bt-loc3"
    assert axes[1, 1].get_title() == "bt-loc4"