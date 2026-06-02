import numpy as np
import pandas as pd
import pytest

import path_loss
from path_loss import (
    load_csv,
    calculate_reference_rssi,
    estimate_path_loss_exponent,
    estimate_distance_from_rssi,
)


def test_load_csv_normalizes_mac_to_uppercase(tmp_path):
    csv_file = tmp_path / "data.csv"
    csv_file.write_text("mac,timestamp,rssi\naa:bb,1,-60\n", encoding="utf-8")

    df = load_csv(csv_file)

    assert df.loc[0, "mac"] == "AA:BB"


def test_calculate_reference_rssi_uses_only_target_mac_and_time_window():
    df = pd.DataFrame({
        "mac": ["AA:BB", "AA:BB", "AA:BB", "CC:DD"],
        "timestamp": [10.0, 20.0, 30.0, 20.0],
        "rssi": [-90.0, -60.0, -70.0, -40.0],
    })

    mean, std, count, stable = calculate_reference_rssi(df, "aa:bb", 15.0, 35.0)

    assert mean == pytest.approx(-65.0)
    assert count == 2
    assert list(stable["rssi"]) == [-60.0, -70.0]


def test_calculate_reference_rssi_raises_when_no_samples():
    df = pd.DataFrame({"mac": ["AA:BB"], "timestamp": [1.0], "rssi": [-60.0]})

    with pytest.raises(ValueError, match="No calibration samples found"):
        calculate_reference_rssi(df, "AA:BB", 10.0, 20.0)


def test_estimate_path_loss_exponent_recovers_known_n():
    rssi_d0 = -60.0
    d0 = 1.0
    true_n = 2.0
    distances = np.array([1.0, 2.0, 4.0, 8.0])
    rssi = rssi_d0 - 10 * true_n * np.log10(distances / d0)
    df = pd.DataFrame({"distance": distances, "rssi": rssi})

    estimated_n = estimate_path_loss_exponent(df, rssi_d0, d0)

    assert estimated_n == pytest.approx(true_n)


@pytest.mark.parametrize("rssi, expected_distance", [
    (-60.0, 1.0),
    (-66.0206, 2.0),
    (-72.0412, 4.0),
])
def test_estimate_distance_from_rssi(rssi, expected_distance):
    distance = estimate_distance_from_rssi(rssi, rssi_d0=-60.0, d0=1.0, n=2.0)

    assert distance == pytest.approx(expected_distance, rel=1e-3)


def test_add_ground_truth_distance_uses_configured_linear_motion(monkeypatch):
    monkeypatch.setattr(path_loss, "WALK_START_TIME", 10.0)
    monkeypatch.setattr(path_loss, "WALK_END_TIME", 20.0)
    monkeypatch.setattr(path_loss, "WALK_START_DISTANCE", 1.0)
    monkeypatch.setattr(path_loss, "WALK_END_DISTANCE", 6.0)

    df = pd.DataFrame({"timestamp": [5.0, 10.0, 15.0, 20.0, 25.0]})

    walk = path_loss.add_ground_truth_distance(df)

    assert list(walk["timestamp"]) == [10.0, 15.0, 20.0]
    np.testing.assert_allclose(walk["distance"], [1.0, 3.5, 6.0])
