import data_store
from plotter import create_live_rssi_figure, update_live_rssi_plot


def test_create_live_rssi_figure_returns_2_by_2_axes():
    fig, axes = create_live_rssi_figure()

    assert fig is not None
    assert axes.shape == (2, 2)


def test_update_live_rssi_plot_empty_data_sets_gateway_titles():
    fig, axes = create_live_rssi_figure()

    update_live_rssi_plot(fig, axes)

    assert axes[0, 0].get_title() == "bt-loc1"
    assert axes[0, 1].get_title() == "bt-loc2"
    assert axes[1, 0].get_title() == "bt-loc3"
    assert axes[1, 1].get_title() == "bt-loc4"


def test_update_live_rssi_plot_with_valid_data_draws_line():
    data_store.store_message({
        "gateway": "bt-loc3",
        "device_addr": "AA:BB",
        "rssi": -60,
        "unixTime": 100,
    })
    fig, axes = create_live_rssi_figure()

    update_live_rssi_plot(fig, axes)

    assert len(axes[1, 0].lines) == 1


def test_update_live_rssi_plot_with_unknown_gateway_does_not_crash():
    data_store.store_message({
        "gateway": "unknown-gateway",
        "device_addr": "AA:BB",
        "rssi": -60,
        "unixTime": 100,
    })
    fig, axes = create_live_rssi_figure()

    update_live_rssi_plot(fig, axes)

    assert all(len(ax.lines) == 0 for ax in axes.flat)
