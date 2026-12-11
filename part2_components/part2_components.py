"""Part 2: components and architecture.

Run from inside this folder:
    python3 part2_components.py

Outputs:
    efficiency_budget.csv, fig1_efficiency_budget.png
    fig2_dark_fringe_readout.png
    fig3_amplifier_gain.png
    fig4_facet_tolerance.png
    fig5_dark_fringe_lock.png
"""
import csv
import os
import sys

sys.dont_write_bytecode = True
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import params as p  # noqa: E402

plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False})
PRE_COLOR, POST_COLOR = "#4C72B0", "#C44E52"


# ------------------------------------------------------------------ helpers
def eta_effective(eta_pre, eta_post, gain_lin):
    """Single efficiency equivalent to the chain loss -> amplifier G -> loss.

    Referred to the amplifier input, post-amplifier loss adds noise
    (1 - eta_post) / (eta_post * G). Normalizing to the coherent case gives
    an equivalent efficiency eta_pre / (1 + (1 - eta_post) / (eta_post * G)).
    With G = 1 this is eta_pre * eta_post, the no-amplifier result.
    """
    a = (1 - eta_post) / eta_post
    return eta_pre / (1 + a / np.asarray(gain_lin))


def reduction_db(eta):
    """Phase-noise reduction [dB] vs coherent probe for an 8 dB source."""
    v = eta * p.V_MINUS_SOURCE + (1 - eta)
    return -10 * np.log10(v)


# ------------------------------------------------------------------ 1. budget
def efficiency_budget():
    rows, cum = [], 1.0
    stages = [(k, v, "before amplifier") for k, v in p.LOSS_DB_PRE_AMP.items()]
    stages += [(k, v, "after amplifier") for k, v in p.LOSS_DB_POST_AMP.items()]
    stages += [("detector_qe", -10 * np.log10(p.DETECTOR_QE), "after amplifier")]
    for name, db, where in stages:
        t = 10 ** (-db / 10)
        cum *= t
        rows.append((name, where, db, t, cum))

    with open("efficiency_budget.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["element", "position", "loss_dB", "transmission", "cumulative"])
        for r in rows:
            w.writerow([r[0], r[1], f"{r[2]:.3f}", f"{r[3]:.4f}", f"{r[4]:.4f}"])

    print("\nEfficiency budget")
    print(f"{'element':18s} {'position':17s} {'loss dB':>8s} {'T':>7s} {'cum':>7s}")
    for r in rows:
        print(f"{r[0]:18s} {r[1]:17s} {r[2]:8.3f} {r[3]:7.4f} {r[4]:7.4f}")
    print(f"eta_pre = {p.ETA_PRE:.3f}, eta_post = {p.ETA_POST:.3f}, "
          f"product = {p.ETA_PRE * p.ETA_POST:.3f}")

    labels = [r[0].replace("_", " ") for r in rows]
    colors = [PRE_COLOR if r[1] == "before amplifier" else POST_COLOR for r in rows]
    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.bar(labels, [r[2] for r in rows], color=colors)
    for b, r in zip(bars, rows):
        ax.text(b.get_x() + b.get_width() / 2, r[2] + 0.02, f"{r[2]:.2f}",
                ha="center", fontsize=9)
    ax.set_ylabel("Loss (dB)")
    ax.set_title("Loss per element (blue: before amplifier, red: after amplifier)")
    ax.tick_params(axis="x", rotation=25)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig("fig1_efficiency_budget.png", dpi=150)
    plt.close(fig)


# ------------------------------------------------------------------ 2. readout
def dark_fringe_readout():
    """At the dark fringe the dark-port power is quadratic in phase (no signal
    to first order), but its field is linear in phase, so homodyne with the LO
    gives a linear signal. The bright port goes to the monitor PD."""
    phi = np.linspace(-0.6, 0.6, 400)
    p_dark = p.P_PROBE * np.sin(phi / 2) ** 2
    p_bright = p.P_PROBE * np.cos(phi / 2) ** 2
    field_dark = np.sqrt(p.P_PROBE) * np.sin(phi / 2)       # sign kept
    homodyne = field_dark / field_dark.max()

    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    ax = axes[0]
    ax.plot(phi * 1e3, p_dark * 1e3, color=POST_COLOR, label="dark port")
    ax.plot(phi * 1e3, p_bright * 1e3, color=PRE_COLOR, label="bright port (monitor PD)")
    ax.set_xlabel("Phase φ (mrad)")
    ax.set_ylabel("Power (mW)")
    ax.set_title("Port powers near the dark fringe")
    ax.legend()
    ax.grid(alpha=0.3)
    ax = axes[1]
    ax.plot(phi * 1e3, homodyne, color="k", label="homodyne (dark port × LO)")
    ax.plot(phi * 1e3, p_dark / p_dark.max(), color=POST_COLOR, ls="--",
            label="dark-port power alone")
    ax.axhline(0, color="gray", lw=0.8)
    ax.set_xlabel("Phase φ (mrad)")
    ax.set_ylabel("Normalized signal")
    ax.set_title("Homodyne gives a linear signal at the dark fringe")
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig("fig2_dark_fringe_readout.png", dpi=150)
    plt.close(fig)


# ------------------------------------------------------------------ 3. amplifier
def amplifier_gain():
    g_db = np.linspace(*p.AMP_GAIN_DB_RANGE, 300)
    eta = eta_effective(p.ETA_PRE, p.ETA_POST, 10 ** (g_db / 10))
    r = reduction_db(eta)
    g_ex = p.AMP_GAIN_DB_EXAMPLE
    eta_ex = eta_effective(p.ETA_PRE, p.ETA_POST, 10 ** (g_ex / 10))

    print("\nAmplifier ring")
    print(f"no amplifier : eta = {p.ETA_PRE * p.ETA_POST:.3f}, "
          f"reduction = {reduction_db(p.ETA_PRE * p.ETA_POST):.2f} dB")
    print(f"G = {g_ex:.0f} dB    : eta_eff = {eta_ex:.3f}, "
          f"reduction = {reduction_db(eta_ex):.2f} dB")
    print(f"G -> infinity: eta_eff = {p.ETA_PRE:.3f}, "
          f"reduction = {reduction_db(p.ETA_PRE):.2f} dB (limited by pre-amp loss)")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 3.8))
    ax1.plot(g_db, eta, color=PRE_COLOR, label="effective efficiency")
    ax1.axhline(p.ETA_PRE, color=PRE_COLOR, ls=":", lw=1, label="limit: pre-amp efficiency")
    ax1.set_xlabel("Amplifier gain G (dB)")
    ax1.set_ylabel("Effective efficiency")
    ax1.set_title("Effective efficiency vs gain")
    ax2.plot(g_db, r, color="k", label="phase-noise reduction")
    ax2.axhline(p.TARGET_REDUCTION_DB, color="crimson", ls="--", lw=1, label="3 dB target")
    ax2.set_xlabel("Amplifier gain G (dB)")
    ax2.set_ylabel("Phase-noise reduction (dB)")
    ax2.set_title("Phase-noise reduction vs gain")
    for ax in (ax1, ax2):
        ax.axvline(g_ex, color="gray", ls=":", lw=1, label=f"example G = {g_ex:.0f} dB")
        ax.legend(fontsize=8, loc="lower right")
        ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig("fig3_amplifier_gain.png", dpi=150)
    plt.close(fig)


def facet_tolerance():
    facet = np.linspace(0, 6, 300)
    fig, ax = plt.subplots(figsize=(7, 4.2))
    print("\nMax edge-coupler loss for 3 dB")
    for g_db in (0, 5, 10, 15):
        r = []
        for f in facet:
            post = dict(p.LOSS_DB_POST_AMP, edge_coupler=f)
            r.append(reduction_db(eta_effective(p.ETA_PRE, p.eta_post(post), 10 ** (g_db / 10))))
        r = np.array(r)
        ax.plot(facet, r, label=f"G = {g_db} dB" + (" (no amplifier)" if g_db == 0 else ""))
        below = np.where(r < p.TARGET_REDUCTION_DB)[0]
        lim = facet[below[0]] if below.size else None
        print(f"  G = {g_db:2d} dB: " + (f"{lim:.2f} dB" if lim is not None else "> 6 dB"))
    ax.axhline(p.TARGET_REDUCTION_DB, color="crimson", ls="--", lw=1, label="3 dB target")
    ax.axvline(p.LOSS_DB_POST_AMP["edge_coupler"], color="gray", ls=":", lw=1,
               label="nominal 1 dB")
    ax.set_xlabel("Edge-coupler loss after the amplifier (dB)")
    ax.set_ylabel("Phase-noise reduction (dB)")
    ax.set_title("The amplifier makes the design tolerant to coupling loss")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig("fig4_facet_tolerance.png", dpi=150)
    plt.close(fig)


# ------------------------------------------------------------------ 4. lock
def dark_fringe_lock(seed=1):
    """Monitor PD on the bright port, small heater dither, lock-in error
    signal proportional to sin(phi). A PI loop drives the reference-arm heater
    to keep phi at the dark fringe. Loop values are illustrative."""
    rng = np.random.default_rng(seed)
    fs, t_end = 10_000, 3.0
    t = np.arange(0, t_end, 1 / fs)
    drift = np.cumsum(rng.normal(0, 0.15 / np.sqrt(fs), t.size)) + 0.8 * np.sin(2 * np.pi * 0.3 * t)
    kp, ki, tau = 0.5, 400.0, 2e-3
    heater, integ, phi_locked = 0.0, 0.0, np.zeros_like(t)
    target = 0.0
    alpha = (1 / fs) / tau
    for i in range(t.size):
        phi = drift[i] + heater
        err = np.sin(phi - target) + rng.normal(0, 1e-3)
        integ += err / fs
        cmd = -(kp * err + ki * integ)
        heater += alpha * (cmd - heater)
        phi_locked[i] = phi
    settle = t > 0.5
    rms = np.sqrt(np.mean(phi_locked[settle] ** 2))
    print(f"\nDark-fringe lock: phase error {np.sqrt(np.mean(drift**2)):.3f} rad rms unlocked, "
          f"{rms * 1e3:.1f} mrad rms locked")

    fig, axes = plt.subplots(2, 1, figsize=(8, 5), sharex=True)
    axes[0].plot(t, drift, color="gray", label="unlocked (thermal drift)")
    axes[0].plot(t, phi_locked, color=PRE_COLOR, label="locked")
    axes[0].set_ylabel("Phase from dark fringe (rad)")
    axes[0].legend(fontsize=8)
    axes[0].grid(alpha=0.3)
    axes[1].plot(t, phi_locked * 1e3, color=PRE_COLOR)
    axes[1].set_ylabel("Locked error (mrad)")
    axes[1].set_xlabel("Time (s)")
    axes[1].set_ylim(-30, 30)
    axes[1].grid(alpha=0.3)
    axes[0].set_title("Dark-fringe lock from the bright-port monitor PD")
    fig.tight_layout()
    fig.savefig("fig5_dark_fringe_lock.png", dpi=150)
    plt.close(fig)


def main():
    efficiency_budget()
    dark_fringe_readout()
    amplifier_gain()
    facet_tolerance()
    dark_fringe_lock()
    print("\nSaved efficiency_budget.csv and fig1 to fig5")


if __name__ == "__main__":
    main()
