import matplotlib.pyplot as plt
from data_store import get_data_snapshot


"""
    Exercise 2 Plot
"""
def create_live_rssi_figure():
    fig, axes = plt.subplots(2, 2, figsize=(16, 9), sharex=False, sharey=True)
    return fig, axes

def update_live_rssi_plot(fig, axes):
    data_snapshot = get_data_snapshot()

    gateway_axis = {
        "bt-loc1": axes[0, 0],
        "bt-loc2": axes[0, 1],
        "bt-loc3": axes[1, 0],
        "bt-loc4": axes[1, 1],
    }

    for ax in axes.flat:
        ax.clear()

    for device_addr, gateways in data_snapshot.items():
        for gateway, values in gateways.items():
            if gateway not in gateway_axis:
                continue

            #if device_addr not in TARGET_DEVICE_ADDR:
            #    continue

            times = list(values["time"])
            rssi_values = list(values["rssi"])

            if not times or not rssi_values:
                continue

            if len(times) != len(rssi_values):
                continue

            ax = gateway_axis[gateway]
            t0 = times[0]
            relative_times = [t - t0 for t in times]

            ax.plot(
                relative_times,
                rssi_values,
                marker="o",
                markersize=3,
                linestyle="-",
                linewidth=1,
                label=f"{device_addr[-5:]} @ {gateway}",
            )

    for gateway, ax in gateway_axis.items():
        ax.set_title(gateway)
        ax.set_xlabel("Time (s)")
        ax.set_ylabel("RSSI (dBm)")
        ax.grid(True)
        handles, labels = ax.get_legend_handles_labels()
        if handles:
            ax.legend(handles, labels, loc="best")

    fig.suptitle("RSSI per Beacon")
    fig.tight_layout()

"""
    Exercise 3 Plot
"""
