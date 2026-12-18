"""Built-in realistic demo datasets with intentional data-quality flaws."""

from __future__ import annotations

import numpy as np
import pandas as pd

DEMO_DATASETS: dict[str, str] = {
    "Structural Sensor Logs": (
        "160+ bridge/beam strain-gauge readings with missing values, duplicate rows, "
        "European comma decimals, padded strings, and mixed timestamp formats."
    ),
    "Monthly Network & Server Metrics": (
        "148 regional infrastructure telemetry records with missing metrics, duplicates, "
        "messy whitespace, comma-formatted percentages, and inconsistent date strings."
    ),
}


def _build_structural_sensor_logs() -> tuple[pd.DataFrame, str]:
    """Generate the Structural Sensor Logs demo dataset with intentional flaws."""
    rng = np.random.default_rng(42)
    n_rows = 150
    base_time = pd.date_range("2025-03-01 08:00:00", periods=n_rows, freq="2h")

    zones = rng.choice(["Zone-A", "Zone-B", "Zone-C", "Zone-D"], size=n_rows, p=[0.3, 0.25, 0.25, 0.2])
    zone_offset = np.array([{"Zone-A": 0.0, "Zone-B": 15.0, "Zone-C": -10.0, "Zone-D": 25.0}[z] for z in zones])

    load_kn = np.round(120.0 + zone_offset + rng.normal(0, 22.0, size=n_rows), 2)
    temp_c = np.round(18.0 + 6.0 * np.sin(np.linspace(0, 4 * np.pi, n_rows)) + rng.normal(0, 1.8, size=n_rows), 1)
    displacement_mm = np.round(
        0.045 * load_kn + 0.12 * (temp_c - 18.0) + rng.normal(0, 0.45, size=n_rows),
        3,
    )

    # Mixed timestamp string formats
    timestamps: list[object] = []
    for i, ts in enumerate(base_time):
        if i % 5 == 0:
            timestamps.append(ts.strftime("%d/%m/%Y %H:%M"))
        elif i % 7 == 0:
            timestamps.append(ts.strftime("%b %d, %Y %H:%M"))
        else:
            timestamps.append(ts.strftime("%Y-%m-%d %H:%M"))

    # Mixed numeric string formatting (European comma decimals & whitespace padding)
    load_col: list[object] = []
    disp_col: list[object] = []
    temp_col: list[object] = []
    zone_col: list[object] = []

    for i in range(n_rows):
        if i % 9 == 0:
            load_col.append(f"{load_kn[i]:.2f}".replace(".", ","))
        elif i % 11 == 0:
            load_col.append(f" {load_kn[i]:.2f} ")
        else:
            load_col.append(f"{load_kn[i]:.2f}")

        if i % 8 == 0:
            disp_col.append(f"{displacement_mm[i]:.3f}".replace(".", ","))
        else:
            disp_col.append(f" {displacement_mm[i]:.3f}" if i % 13 == 0 else f"{displacement_mm[i]:.3f}")

        temp_col.append(float(temp_c[i]))

        z = str(zones[i])
        if i % 4 == 0:
            zone_col.append(f"  {z} ")
        elif i % 6 == 0:
            zone_col.append(f"{z}  ")
        else:
            zone_col.append(z)

    # Inject missing values (~6-7%)
    for idx in rng.choice(n_rows, size=10, replace=False):
        load_col[int(idx)] = np.nan
    for idx in rng.choice(n_rows, size=9, replace=False):
        disp_col[int(idx)] = np.nan
    for idx in rng.choice(n_rows, size=8, replace=False):
        temp_col[int(idx)] = np.nan
    for idx in rng.choice(n_rows, size=6, replace=False):
        zone_col[int(idx)] = None

    df = pd.DataFrame(
        {
            "Timestamp": timestamps,
            "Load_kN": load_col,
            "Displacement_mm": disp_col,
            "Temp_C ": temp_col,  # Intentional trailing space in column header
            "Sensor_Zone": zone_col,
        }
    )

    # Append 10 exact duplicate rows
    dup_indices = rng.choice(n_rows, size=10, replace=False)
    duplicates = df.iloc[dup_indices].copy()
    df = pd.concat([df, duplicates], ignore_index=True)

    return df, "structural_sensor_logs_demo.csv"


def _build_network_server_metrics() -> tuple[pd.DataFrame, str]:
    """Generate the Monthly Network & Server Metrics demo dataset with intentional flaws."""
    rng = np.random.default_rng(108)
    n_rows = 140
    base_dates = pd.date_range("2024-01-01", periods=n_rows, freq="3D")

    regions = rng.choice(["us-east", "eu-central", "ap-south", "us-west"], size=n_rows, p=[0.3, 0.25, 0.2, 0.25])
    region_latency_base = np.array(
        [{"us-east": 22.0, "eu-central": 28.0, "ap-south": 48.0, "us-west": 26.0}[r] for r in regions]
    )

    latency_ms = np.round(region_latency_base + rng.gamma(shape=2.5, scale=4.2, size=n_rows), 2)
    packet_loss = np.round(np.clip(0.015 * (latency_ms - 18.0) + rng.normal(0.2, 0.18, size=n_rows), 0.01, 4.5), 3)
    uptime_pct = np.round(np.clip(100.0 - 0.55 * packet_loss - 0.008 * latency_ms + rng.normal(0, 0.08, size=n_rows), 95.0, 100.0), 3)

    dates_col: list[object] = []
    for i, dt in enumerate(base_dates):
        if i % 6 == 0:
            dates_col.append(dt.strftime("%d/%m/%Y"))
        elif i % 9 == 0:
            dates_col.append(dt.strftime("%b %d, %Y"))
        elif i % 11 == 0:
            dates_col.append(dt.strftime("%Y.%m.%d"))
        else:
            dates_col.append(dt.strftime("%Y-%m-%d"))

    latency_col: list[object] = []
    loss_col: list[object] = []
    uptime_col: list[object] = []
    region_col: list[object] = []

    for i in range(n_rows):
        latency_col.append(
            f"{latency_ms[i]:.2f}".replace(".", ",") if i % 10 == 0 else f" {latency_ms[i]:.2f} " if i % 12 == 0 else f"{latency_ms[i]:.2f}"
        )
        loss_col.append(float(packet_loss[i]))
        uptime_col.append(
            f"{uptime_pct[i]:.3f}".replace(".", ",") if i % 7 == 0 else f"{uptime_pct[i]:.3f}"
        )
        reg = str(regions[i])
        region_col.append(f" {reg}  " if i % 5 == 0 else reg)

    for idx in rng.choice(n_rows, size=8, replace=False):
        latency_col[int(idx)] = np.nan
    for idx in rng.choice(n_rows, size=7, replace=False):
        loss_col[int(idx)] = np.nan
    for idx in rng.choice(n_rows, size=6, replace=False):
        uptime_col[int(idx)] = np.nan
    for idx in rng.choice(n_rows, size=5, replace=False):
        region_col[int(idx)] = None

    df = pd.DataFrame(
        {
            "Date": dates_col,
            "Latency_ms": latency_col,
            "Packet_Loss_Pct": loss_col,
            "Uptime_Pct": uptime_col,
            "Region ": region_col,  # Intentional trailing space in column header
        }
    )

    dup_indices = rng.choice(n_rows, size=8, replace=False)
    duplicates = df.iloc[dup_indices].copy()
    df = pd.concat([df, duplicates], ignore_index=True)

    return df, "network_server_metrics_demo.csv"


def load_demo_dataset(name: str) -> tuple[pd.DataFrame, str]:
    """Load one of the built-in demo datasets by display name."""
    if name == "Structural Sensor Logs":
        return _build_structural_sensor_logs()
    if name == "Monthly Network & Server Metrics":
        return _build_network_server_metrics()
    raise ValueError(f"Unknown demo dataset: {name!r}. Available: {list(DEMO_DATASETS)}")
