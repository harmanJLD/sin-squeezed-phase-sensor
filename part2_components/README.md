**Part 2: components and architecture**

All numbers come from `../params.py`.

**Architecture**

![Architecture](../docs/architecture.png)

1. One laser provides the pumps, the 1 mW probe and the local oscillator (LO).
2. Two coupled SiN rings (the squeezer) make 8 dB of squeezed vacuum. A pump filter (unbalanced MZI) removes the pumps.
3. The first 50:50 MMI mixes the squeezed vacuum with the probe and splits them into a sensing arm (picks up φ) and a reference arm.
4. A heater on the reference arm holds the interferometer at the dark fringe. The second 50:50 MMI recombines the arms.
5. **Bright port:** goes through an edge coupler to a monitor PD, which locks the dark fringe.
6. **Dark port:** goes to the amplifier ring, a SiN phase-sensitive amplifier (PSA) with gain G, pumped by the same laser.
7. After the amplifier, a second pump filter and an edge coupler take the light off chip.
8. Balanced homodyne detection mixes the dark port with the LO.
9. Control and calibration lock the ring resonances, squeeze angle, dark fringe and amplifier phase.

**Why the amplifier helps**

Losses after the amplifier are divided by the gain G, so the edge coupler (the biggest loss) matters much less. Referred to the amplifier input:

```
V_eff = V_pre + (1 - eta_post) / (eta_post * G)
```

**What the code does**

- `fig1_efficiency_budget.png` and `efficiency_budget.csv`: loss per element, split into before and after the amplifier
- `fig2_dark_fringe_readout.png`: port powers near the dark fringe. Homodyne with the LO gives a linear signal where the dark-port power alone gives none.
- `fig3_amplifier_gain.png`: effective efficiency and phase-noise reduction vs gain G
- `fig4_facet_tolerance.png`: phase-noise reduction vs edge-coupler loss, for several gains
- `fig5_dark_fringe_lock.png`: heater lock using the bright-port monitor PD. The loop values are illustrative.

**Key numbers**

| Quantity | Value |
| --- | --- |
| Efficiency before amplifier | 0.861 |
| Efficiency after amplifier (incl. detector) | 0.729 |
| No amplifier | 0.628 total, 3.26 dB reduction |
| G = 10 dB (example) | 0.830 effective, 5.21 dB reduction |
| Limit as G grows | 0.861, 5.60 dB (set by losses before the amplifier) |
| Max edge-coupler loss for 3 dB | 1.26 dB with no amplifier, 3.49 dB at G = 5 dB, above 6 dB at G = 10 dB |

The gain G hasn't been chosen yet. 10 dB is used as an example, and the plots sweep 0 to 20 dB.

**Assumptions**

- MMI, waveguide and amplifier-ring input losses are assumed values. The pump filter, edge coupler and detector values come from the proposal.
- The amplifier is an ideal noiseless PSA, aligned to the signal quadrature.
- Homodyne visibility is 1 and there is no electronic noise.

**Approximate costs**

All the on-chip parts (rings, MMIs, filters, heaters, amplifier ring, edge couplers) come on one SiN chip. Their cost is a share of a foundry run, not per part.

| Part | Example | Approx. cost (USD) | Source |
| --- | --- | --- | --- |
| SiN chip (all on-chip parts) | Multi-project wafer (MPW) run at a SiN foundry (LIGENTEC, LioniX, imec) | Quote-based | [LioniX MPW](https://www.lionix-international.com/photonics/mpw/get-triplex-mpw/), [imec MPW](https://imec-int.com/en/what-we-offer/development/sin-photonics-mpw-runs) |
| Laser source, 1550 nm | Thorlabs TL1550-B tunable laser | ~21,900 | [Thorlabs catalog](https://www.thorlabs.us/catalogpages/v20/1085.pdf) |
| Pump amplifier (EDFA) | Benchtop C-band EDFA | ~950 to 4,650 | [L-com](https://www.l-com.com/Fiber-EDFA-1550nm-Booster-Amplifier-1-FC-port-78-channels-14dBm-1RU-19%22-rack-mountable), [MIT wiki (Optilab)](https://wikis.mit.edu/confluence/display/abinitio/EDFA+Fiber+Amplifier) |
| Balanced homodyne detector | Thorlabs PDB110C (InGaAs) | ~1,100 | [Thorlabs catalog](https://www.thorlabs.com/catalogpages/v20/1295.pdf) |
| Monitor PD | Thorlabs SM05PD4B (InGaAs) | ~200 | [Thorlabs catalog](https://www.thorlabs.com/catalogpages/929.pdf) |

Catalog prices may be out of date, so check them before quoting.

**Run**

```
python3 part2_components.py
```
