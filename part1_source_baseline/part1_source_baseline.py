"""Part 1 base code: shot-noise baseline and the squeezed-light advantage.

Starting point to build on. Run from inside this folder:
    python3 part1_source_baseline.py
"""
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import params as p  # noqa: E402


def coherent_limit(power_w):
    """Shot-noise-limited phase sensitivity [rad/sqrt(Hz)] for probe power P."""
    return np.sqrt(p.PHOTON_ENERGY / np.asarray(power_w))


def squeezed_limit(power_w, v_squeezed):
    """Phase sensitivity with squeezed vacuum in the dark port (lossless)."""
    return coherent_limit(power_w) * np.sqrt(v_squeezed)


def measured_variance(v_s, eta):
    """Squeezed variance after loss: loss mixes in vacuum."""
    return eta * v_s + (1 - eta)


def main():
    # 1. Baseline at the 1 mW power cap
    dphi_coh = coherent_limit(p.P_PROBE)
    dphi_sq = squeezed_limit(p.P_PROBE, p.V_MINUS_SOURCE)
    print(f"Coherent limit at 1 mW        : {dphi_coh:.3e} rad/sqrt(Hz)")
    print(f"Squeezed (8 dB, lossless)     : {dphi_sq:.3e} rad/sqrt(Hz)")

    # 2. Zero-loss check: with no loss the model must return the full 8 dB
    assert np.isclose(measured_variance(p.V_MINUS_SOURCE, 1.0), p.V_MINUS_SOURCE)
    assert np.isclose(measured_variance(p.V_MINUS_SOURCE, 0.0), 1.0)
    print("PASS: zero-loss check (eta = 1 gives -8.00 dB)")

    # 3. One basic plot: coherent vs squeezed sensitivity vs probe power
    power = np.logspace(-6, -1, 200)
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    ax.loglog(power * 1e3, coherent_limit(power), label="Coherent (shot-noise limit)")
    ax.loglog(power * 1e3, squeezed_limit(power, p.V_MINUS_SOURCE),
              label="Squeezed vacuum, 8 dB, lossless")
    ax.axvline(p.P_PROBE * 1e3, color="k", ls=":", label="1 mW power cap")
    ax.set_xlabel("Probe power (mW)")
    ax.set_ylabel(r"Phase sensitivity (rad/$\sqrt{\mathrm{Hz}}$)")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig("fig1_coherent_vs_squeezed.png", dpi=150)
    print("Saved fig1_coherent_vs_squeezed.png")

    # TODO: ideas to build on are listed in README.md


if __name__ == "__main__":
    main()
