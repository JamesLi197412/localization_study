import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider
from matplotlib.patches import Circle

from config import (
    D0,
    RSSI_D0,
    PATH_LOSS_N,
    TIME_BIN_SIZE,
    DATASETS,
    BEACON_MAP,
    BEACON_COLORS
)

# Model from III
def rssi_to_distance(rssi):
    return D0 * 10 ** ((RSSI_D0 - rssi) / (10 * PATH_LOSS_N))

# ============================================================
# Read Files and filter out only relevant MAC address
# Output:
    Time_bin, Beacon, RSSI, samples, distance
# ============================================================
def load_distance_table(csv_file, target_macs):
    df = pd.read_csv(csv_file)

    target_macs = [mac.lower() for mac in target_macs]
    df["mac_norm"] = df["mac"].str.lower()
    df = df[df["mac_norm"].isin(target_macs)].copy()

    # Find out beacon
    df["beacon"] = df["topic"].str.split("/").str[-1]
    df = df[df["beacon"].isin(BEACON_MAP)].copy()

    # relative times
    t0 = df["timestamp"].min()
    df["time_rel"] = df["timestamp"] - t0
    df["time_bin"] = np.floor(df["time_rel"] / TIME_BIN_SIZE) * TIME_BIN_SIZE

    grouped = (
        df.groupby(["time_bin", "beacon"], as_index=False)
        .agg(rssi=("rssi", "median"))
    )

    # Call the model to convert time to distance
    grouped["distance"] = rssi_to_distance(grouped["rssi"])

    return grouped.pivot(
        index="time_bin",
        columns="beacon",
        values="distance",
    ).sort_index()

def estimate_position(distance_row):
    xs = np.linspace(-2, 14, 321)
    ys = np.linspace(-1, 20, 421)
    X, Y = np.meshgrid(xs, ys)

    error = np.zeros_like(X)
    count = 0

    for beacon, distance in distance_row.items():
        if beacon not in BEACON_MAP or pd.isna(distance):
            continue

        bx, by = BEACON_MAP[beacon]
        predicted = np.sqrt((X - bx) ** 2 + (Y - by) ** 2)
        error += (predicted - distance) ** 2
        count += 1

    if count < 2:
        return np.nan, np.nan

    best = np.unravel_index(np.argmin(error), error.shape)
    return X[best], Y[best]

def estimate_positions_over_time(distance_table):
    rows = []

    for time_bin, distance_row in distance_table.iterrows():
        x, y = estimate_position(distance_row)
        rows.append({"time": time_bin, "x": x, "y": y})

    return pd.DataFrame(rows)

def summarize_static_position(position_df):
    valid = position_df.dropna(subset=["x", "y"])

    final_x = valid["x"].median()
    final_y = valid["y"].median()

    uncertainty = np.sqrt(
        np.mean((valid["x"] - final_x) ** 2 + (valid["y"] - final_y) ** 2)
    )

    return final_x, final_y, uncertainty

def plot_walk_with_time_slider(distance_table, position_df, trail_seconds=15):
    """
        The route jumps because RSSI is very noisy.
        A small RSSI change can produce a large distance change, so the “best” (x, y) point can suddenly move.
    """
    valid = position_df.dropna(subset=["x", "y"]).copy()
    valid = valid.sort_values("time")
    print(valid.head(30))

    ## Smooth the value by windowing
    valid["x_smooth"] = valid["x"].rolling(
        window=5,
        center=True,
        min_periods=1,
    ).median()

    valid["y_smooth"] = valid["y"].rolling(
        window=5,
        center=True,
        min_periods=1,
    ).median()

    times = distance_table.index.to_numpy()

    fig, ax = plt.subplots(figsize=(8, 8))
    plt.subplots_adjust(bottom=0.16)

    slider_ax = fig.add_axes([0.18, 0.06, 0.65, 0.03])
    slider = Slider(
        slider_ax,
        "Time (s)",
        0,
        len(times) - 1,
        valinit=0,
        valstep=1,
    )

    def draw(index):
        index = int(index)
        current_time = times[index]
        distance_row = distance_table.iloc[index]

        ax.clear()

        for beacon, (bx, by) in BEACON_MAP.items():
            ax.scatter(bx, by, marker="^", s=130)
            ax.text(bx + 0.2, by + 0.2, beacon)

            if beacon in distance_row and pd.notna(distance_row[beacon]):
                distance = distance_row[beacon]

                circle = Circle(
                    (bx, by),
                    distance,
                    fill=False,
                    linestyle="--",
                    linewidth=1.5,
                    alpha=0.7,
                )
                ax.add_patch(circle)

                ax.text(
                    bx + 0.2,
                    by - 0.5,
                    f"{distance:.1f} m",
                    fontsize=8,
                )

        history = valid[valid["time"] <= current_time]
        recent = valid[
            (valid["time"] >= current_time - trail_seconds)
            & (valid["time"] <= current_time)
        ]

        ax.scatter(
            valid["x"],
            valid["y"],
            color="lightgray",
            s=20,
            alpha=0.4,
            label="all estimates",
        )

        ax.plot(
            history["x_smooth"],
            history["y_smooth"],
            color="gray",
            linewidth=1,
            alpha=0.5,
            label="route history",
        )

        ax.plot(
            recent["x_smooth"],
            recent["y_smooth"],
            color="black",
            linewidth=2,
            label="recent route",
        )

        if not history.empty:
            current = history.iloc[-1]
            ax.scatter(
                current["x_smooth"],
                current["y_smooth"],
                color="red",
                s=100,
                label="current position",
            )
            ax.text(
                current["x_smooth"] + 0.2,
                current["y_smooth"] + 0.2,
                f"t={current_time:.1f}s",
            )

        if not valid.empty:
            start = valid.iloc[0]
            ax.scatter(start["x_smooth"], start["y_smooth"], color="green", s=100)
            ax.text(start["x_smooth"] + 0.2, start["y_smooth"] + 0.2, "start")

        ax.set_title(f"Walking route at t = {current_time:.1f} s")
        ax.set_xlabel("x [m]")
        ax.set_ylabel("y [m]")
        ax.set_xlim(-2, 14)
        ax.set_ylim(-2, 20)
        ax.set_aspect("equal", adjustable="box")
        ax.grid(True)
        ax.legend(loc="upper left")

        fig.canvas.draw_idle()

    slider.on_changed(draw)
    draw(0)
    plt.show()


def main():
    summaries = []

    for name, (filename, macs) in DATASETS.items():
        distance_table = load_distance_table(filename, macs)
        position_df = estimate_positions_over_time(distance_table)

        if name == "walk":
            plot_walk_with_time_slider(distance_table, position_df)
            continue

        final_x, final_y, uncertainty = summarize_static_position(position_df)
        summaries.append({
            "position": name,
            "x": final_x,
            "y": final_y,
            "uncertainty": uncertainty,
        })

    summary_df = pd.DataFrame(summaries)
    #print(summary_df.head())

if __name__ == "__main__":
    main()