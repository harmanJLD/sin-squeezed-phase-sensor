"""Noise model for the squeezed-light phase sensor with an amplifier ring.

Variances are in shot-noise units (vacuum = 1).

Chain: squeezed source -> loss eta_pre -> phase-sensitive amplifier (gain G)
       -> loss eta_post -> homodyne detection.

Referred back to the amplifier input, the noise is
    V_eff = V_pre + (1 - eta_post) / (eta_post * G)
so losses after the amplifier are divided by G. The figure of merit is the
noise relative to the same device run on a coherent probe (vacuum in the dark
port, V_source = 1):
    R = V_eff(squeezed) / V_eff(vacuum)
With G = 1 this reduces to the usual eta*V_s + (1 - eta), eta = eta_pre*eta_post.
"""
import numpy as np


def after_loss(v, eta):
    """Variance after a beamsplitter loss that mixes in vacuum."""
    return eta * np.asarray(v) + (1 - eta)


def with_jitter(v_minus, v_plus, sigma):
    """Squeezed-quadrature variance with Gaussian squeeze-angle jitter sigma [rad]."""
    cos2 = (1 + np.exp(-2 * np.asarray(sigma) ** 2)) / 2
    return v_minus * cos2 + v_plus * (1 - cos2)


def referred_noise(v_source, eta_pre, eta_post, gain_lin):
    """Noise referred to the amplifier input, in shot-noise units."""
    v_pre = after_loss(v_source, eta_pre)
    return v_pre + (1 - eta_post) / (eta_post * np.asarray(gain_lin))


def reduction_db(v_source, eta_pre, eta_post, gain_lin=1.0):
    """Phase-noise reduction [dB] vs the same device with a coherent probe."""
    sq = referred_noise(v_source, eta_pre, eta_post, gain_lin)
    coh = referred_noise(1.0, eta_pre, eta_post, gain_lin)
    return -10 * np.log10(sq / coh)
