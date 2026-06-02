import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"

for path in (str(SRC), str(ROOT)):
    if path not in sys.path:
        sys.path.insert(0, path)

import matplotlib

matplotlib.use("Agg")

import pytest
import matplotlib.pyplot as plt


@pytest.fixture(autouse=True)
def clear_global_iot_data():
    """Keep tests independent by clearing the global in-memory store."""
    import data_store

    with data_store.data_lock:
        data_store.iot_data.clear()

    plt.close("all")

    yield

    with data_store.data_lock:
        data_store.iot_data.clear()
