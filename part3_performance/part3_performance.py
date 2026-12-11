"""Part 3 base code: performance of the sensor.

Starting point to build on. Run from inside this folder:
    python3 part3_performance.py
"""
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import params as p  # noqa: E402
import noise_model as nm  # noqa: E402


def main():
    # 1. Checks: with no loss we get the full 8 dB, with full loss 0 dB
    assert np.isclose(nm.reduction_db(p.V_MINUS_SOURCE, 1.0, 1.0), 8.0)
    assert np.isclose(nm.reduction_db(p.V_MINUS_SOURCE, 1e-9, 1.0), 0.0, atol=1e-6)
    print("PASS: model checks")

    # 2. Design point, with and without the amplifier
    g_lin = 10 ** (p.AMP_GAIN_DB_EXAMPLE / 10)
    r_no_amp = nm.reduction_db(p.V_MINUS_SOURCE, p.ETA_PRE, p.ETA_POST, 1.0)
    r_amp = nm.reduction_db(p.V_MINUS_SOURCE, p.ETA_PRE, p.ETA_POST, g_lin)
    print(f"Reduction, no amplifier       : {r_no_amp:.2f} dB")
    print(f"Reduction, G = {p.AMP_GAIN_DB_EXAMPLE:.0f} dB (example) : {r_amp:.2f} dB")

    # 3. One basic sweep: reduction vs total efficiency (no amplifier)
    eta = np.linspace(0.01, 1, 300)
    r = nm.reduction_db(p.V_MINUS_SOURCE, eta, 1.0, 1.0)
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    ax.plot(eta, r, label="8 dB source")
    ax.axhline(p.TARGET_REDUCTION_DB, color="crimson", ls="--", label="3 dB target")
    ax.set_xlabel("Total efficiency, ring output to photocurrent")
    ax.set_ylabel("Phase-noise reduction (dB)")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig("fig1_reduction_vs_efficiency.png", dpi=150)
    print("Saved fig1_reduction_vs_efficiency.png")

    # TODO: ideas to build on are listed in README.md


if __name__ == "__main__":
    main()
