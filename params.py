"""Shared parameters for the squeezed-light SiN phase sensor.

All parts import their numbers from this file so they stay consistent.
Change a value here, not in the part scripts.

Architecture (current version):
laser (pumps + probe + LO) -> squeezer (coupled SiN rings) -> pump filter
-> 50:50 MMI (squeezed vacuum + 1 mW probe) -> sensing / reference arms
-> 50:50 MMI -> bright port: edge coupler -> monitor PD (dark-fringe lock)
             -> dark port: amplifier ring (SiN phase-sensitive amplifier, gain G)
                -> 2nd pump filter -> edge coupler -> balanced homodyne (dark port x LO)
"""
import numpy as np

# ---------------------------------------------------------------- constants
H = 6.62607015e-34          # Planck constant [J s]
C = 299_792_458.0           # speed of light [m/s]
E_CHARGE = 1.602176634e-19  # elementary charge [C]

# ---------------------------------------------------------------- operating point
WAVELENGTH = 1550e-9        # [m]
NU = C / WAVELENGTH         # optical frequency [Hz]
PHOTON_ENERGY = H * NU      # [J], about 1.28e-19
P_PROBE = 1e-3              # probe power at interferometer input [W] (power cap)

# ---------------------------------------------------------------- quantum source
# 8 dB of squeezing at the ring output waveguide. This ALREADY includes the
# ring escape efficiency, so ring escape is NOT part of the loss budget below.
SQZ_DB_AT_RING_OUTPUT = 8.0
RING_ESCAPE_EFF = 0.90      # used only to model the source, never in the loss budget

# ---------------------------------------------------------------- losses (dB)
# Losses BEFORE the amplifier ring: they hit the squeezed state directly.
LOSS_DB_PRE_AMP = {
    "pump_filter": 0.15,    # unbalanced MZI pump filter (proposal)
    "mmi_1": 0.10,          # assumed
    "waveguide_arm": 0.10,  # assumed
    "mmi_2": 0.10,          # assumed
    "amp_ring_input": 0.20, # coupling/insertion loss into the amplifier ring (assumed)
}
# Losses AFTER the amplifier ring: their effect shrinks as the gain G grows.
LOSS_DB_POST_AMP = {
    "pump_filter_2": 0.15,  # second-stage pump filter (assumed, same as first)
    "edge_coupler": 1.00,   # chip-to-fiber facet, nominal (proposal)
}
DETECTOR_QE = 0.95          # balanced InGaAs photodiodes (proposal)

# ---------------------------------------------------------------- amplifier
# Gain of the phase-sensitive amplifier (PSA) ring. Not fixed yet:
# sweep AMP_GAIN_DB_RANGE and use AMP_GAIN_DB_EXAMPLE as a placeholder.
AMP_GAIN_DB_RANGE = (0.0, 20.0)
AMP_GAIN_DB_EXAMPLE = 10.0

# ---------------------------------------------------------------- targets
TARGET_REDUCTION_DB = 3.0   # required phase-noise reduction vs coherent probe
JITTER_RMS = 20e-3          # squeeze-angle jitter, rms [rad]


def db_to_lin(db):
    """Loss or gain in dB -> linear factor (loss: transmission 0..1)."""
    return 10 ** (-np.asarray(db) / 10)


def lin_to_db(x):
    """Variance relative to shot noise -> dB (negative = below shot noise)."""
    return 10 * np.log10(x)


def eta_pre(loss_db=None):
    """Efficiency from ring output to amplifier input."""
    loss_db = LOSS_DB_PRE_AMP if loss_db is None else loss_db
    return float(np.prod(db_to_lin(list(loss_db.values()))))


def eta_post(loss_db=None, detector_qe=DETECTOR_QE):
    """Efficiency from amplifier output to photocurrent."""
    loss_db = LOSS_DB_POST_AMP if loss_db is None else loss_db
    return float(np.prod(db_to_lin(list(loss_db.values()))) * detector_qe)


V_MINUS_SOURCE = 10 ** (-SQZ_DB_AT_RING_OUTPUT / 10)    # about 0.158

ETA_PRE = eta_pre()         # about 0.86
ETA_POST = eta_post()       # about 0.73

if __name__ == "__main__":
    print(f"photon energy        : {PHOTON_ENERGY:.3e} J")
    print(f"eta before amplifier : {ETA_PRE:.3f}")
    print(f"eta after amplifier  : {ETA_POST:.3f}")
    print(f"total, no amplifier  : {ETA_PRE * ETA_POST:.3f}")
    print(f"V_minus at source    : {V_MINUS_SOURCE:.4f} ({lin_to_db(V_MINUS_SOURCE):.2f} dB)")
