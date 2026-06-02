import numpy as np
import pandas as pd
import pytest

from path_loss import estimate_distance_from_rssi, estimate_path_loss_exponent


def test_estimate_path_loss_exponent_recovers_known_model():
    rssi_d0 = -58.0
    d0 = 3.0
    true_n = 2.4
    distances = np.array([1.5, 3.0, 6.0, 12.0])
    rssi = rssi_d0 - 10 * true_n * np.log10(distances / d0)
    walk_df = pd.DataFrame({"distance": distances, "rssi": rssi})

    estimated_n = estimate_path_loss_exponent(walk_df, rssi_d0, d0)

    assert estimated_n == pytest.approx(true_n)


def test_estimate_path_loss_exponent_ignores_non_positive_distances():
    rssi_d0 = -60.0
    d0 = 1.0
    true_n = 2.0
    distances = np.array([0.0, -1.0, 2.0, 4.0])
    rssi = np.array([-10.0, -20.0, -66.0206, -72.0412])
    walk_df = pd.DataFrame({"distance": distances, "rssi": rssi})

    estimated_n = estimate_path_loss_exponent(walk_df, rssi_d0, d0)

    assert estimated_n == pytest.approx(true_n, rel=1e-3)


def test_estimate_distance_from_rssi_supports_numpy_arrays():
    rssi = np.array([-60.0, -66.0206, -72.0412])

    distances = estimate_distance_from_rssi(rssi, rssi_d0=-60.0, d0=1.0, n=2.0)

    np.testing.assert_allclose(distances, np.array([1.0, 2.0, 4.0]), rtol=1e-3)
