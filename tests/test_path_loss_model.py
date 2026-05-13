import numpy as np

import ble_rssi_path_loss as app


def test_load_measurements_filters_gateway(tmp_path):
    csv_file = tmp_path / "measurements.csv"

    csv_file.write_text(
        "timestamp,device_addr,gateway,rssi,distance_m\n"
        "1,AA,bt-loc3,-60,1\n"
        "2,AA,bt-loc4,-80,1\n"
        "3,AA,bt-loc3,-70,2\n",
        encoding="utf-8",
    )

    distances, rssi = app.load_measurements(
        filename=str(csv_file),
        target_gateway="bt-loc3",
    )

    assert list(distances) == [1.0, 2.0]
    assert list(rssi) == [-60.0, -70.0]


def test_summarize_by_distance():
    distances = np.array([1, 1, 1, 2, 2, 4])
    rssi = np.array([-50, -52, -54, -60, -62, -70])

    summary_distances, median_rssi, mean_rssi, std_rssi = app.summarize_by_distance(
        distances,
        rssi,
    )

    assert list(summary_distances) == [1, 2, 4]
    assert list(median_rssi) == [-52.0, -61.0, -70.0]


def test_fit_path_loss_model_returns_reasonable_values():
    distances = np.array([1, 2, 4, 8])
    rssi = np.array([-55, -64, -73, -82])

    A, n = app.fit_path_loss_model(distances, rssi)

    assert -60 < A < -50
    assert 2.0 < n < 4.0


def test_predict_rssi_decreases_with_distance():
    A = -55
    n = 2.5

    rssi_1m = app.predict_rssi(1, A, n)
    rssi_5m = app.predict_rssi(5, A, n)

    assert rssi_5m < rssi_1m


def test_estimate_distance_from_rssi_inverse_of_predict():
    A = -55
    n = 2.5

    true_distance = 4.0
    rssi = app.predict_rssi(true_distance, A, n)
    estimated_distance = app.estimate_distance_from_rssi(rssi, A, n)

    assert abs(estimated_distance - true_distance) < 1e-6


def test_rmse_and_mae_are_positive():
    true = np.array([1, 2, 3])
    pred = np.array([1, 2.5, 2])

    rmse = app.calculate_rmse(true, pred)
    mae = app.calculate_mae(true, pred)

    assert rmse > 0
    assert mae > 0
    assert rmse >= mae