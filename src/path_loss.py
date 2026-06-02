### Large - Scale
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from config import (CALIBRATION_FILE, WALK_FILE, TARGET_MAC_CAL,
                    TARGET_MAC_WALK, D0,CAL_START,CAL_END, WALK_START_TIME, WALK_END_TIME, WALK_START_DISTANCE, WALK_END_DISTANCE)


def load_csv(path):
    df = pd.read_csv(path)
    df["mac"] = df["mac"].str.upper()
    return df

def calculate_reference_rssi(cal_df, target_mac, start_time, end_time):
    target_mac = target_mac.upper()

    stable = cal_df[
        (cal_df["mac"] == target_mac) &
        (cal_df["timestamp"] >= start_time) &
        (cal_df["timestamp"] <= end_time)
    ].copy()

    if stable.empty:
        raise ValueError("No calibration samples found. Check MAC address and time interval.")

    rssi_mean = stable["rssi"].mean()
    rssi_std = stable["rssi"].std()
    sample_count = len(stable)

    return rssi_mean, rssi_std, sample_count, stable


def add_ground_truth_distance(walk_df):
    walk = walk_df[
        (walk_df["timestamp"] >= WALK_START_TIME) &
        (walk_df["timestamp"] <= WALK_END_TIME)
    ].copy()

    speed = (WALK_END_DISTANCE - WALK_START_DISTANCE) / (WALK_END_TIME - WALK_START_TIME)

    walk["distance"] = WALK_START_DISTANCE + speed * (walk["timestamp"] - WALK_START_TIME)

    return walk


def estimate_path_loss_exponent(walk_df, rssi_d0, d0):
    valid = walk_df[walk_df["distance"] > 0].copy()

    x = 10 * np.log10(valid["distance"] / d0)
    y = rssi_d0 - valid["rssi"]

    n = np.sum(x * y) / np.sum(x * x)

    return n


def estimate_distance_from_rssi(rssi, rssi_d0, d0, n):
    return d0 * 10 ** ((rssi_d0 - rssi) / (10 * n))

def main():
    cal_df = load_csv(CALIBRATION_FILE)
    walk_df = load_csv(WALK_FILE)

    rssi_d0, rssi_std, sample_count, cal_stable = calculate_reference_rssi(
        cal_df,
        TARGET_MAC_CAL,
        CAL_START,
        CAL_END
    )

    walk_target = walk_df[walk_df["mac"] == TARGET_MAC_WALK.upper()].copy()
    walk_target = add_ground_truth_distance(walk_target)

    n = estimate_path_loss_exponent(walk_target, rssi_d0, D0)

    walk_target["estimated_distance"] = estimate_distance_from_rssi(
        walk_target["rssi"],
        rssi_d0,
        D0,
        n
    )

    mae = np.mean(np.abs(walk_target["estimated_distance"] - walk_target["distance"]))
    rmse = np.sqrt(np.mean((walk_target["estimated_distance"] - walk_target["distance"]) ** 2))

    # Plot RSSI vs distance
    d_plot = np.linspace(0.1, 6.0, 300)
    rssi_model = rssi_d0 - 10 * n * np.log10(d_plot / D0)

    plt.figure(figsize=(10, 6))
    plt.scatter(walk_target["distance"], walk_target["rssi"], s=10, label="Measured RSSI")
    plt.plot(d_plot, rssi_model, label=f"Fitted model: n={n:.2f}, RSSI(d0)={rssi_d0:.1f} dBm")
    plt.axvline(D0, linestyle="--", label=f"d0={D0} m")
    plt.scatter([D0], [rssi_d0], marker="x", s=100, label="Calibration point")

    plt.xlabel("Distance (m)")
    plt.ylabel("RSSI (dBm)")
    plt.title("Log-distance Path Loss Model")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig("path_loss_model.png", dpi=200)
    plt.show()

    # Plot true distance vs estimated distance
    plt.figure(figsize=(10, 6))
    plt.plot(walk_target["timestamp"], walk_target["distance"], label="True distance")
    plt.plot(walk_target["timestamp"], walk_target["estimated_distance"], label="Estimated distance from RSSI")

    plt.xlabel("Time (s)")
    plt.ylabel("Distance (m)")
    plt.title("Distance Estimation Evaluation")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig("distance_evaluation.png", dpi=200)
    plt.show()

if __name__ == "__main__":
    main()
