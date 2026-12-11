**Squeezed-Light Phase Sensor on a Silicon Nitride Chip**

**Team:** Avni, Armaan, Harman

Design and simulation code for an on-chip Mach-Zehnder phase sensor at 1550 nm. It injects squeezed vacuum into the dark port to beat the shot-noise limit when probe power is capped at 1 mW. A phase-sensitive amplifier ring after the interferometer makes the design tolerant to the losses that come after it, mainly the edge coupler.

![Architecture](docs/architecture.png)

**Design summary**

- **Source:** single-mode squeezed vacuum from two coupled SiN rings, pumped below threshold (four-wave mixing), 8 dB at the ring output
- **Interferometer:** pump filter, two 50:50 MMIs, sensing and reference arms; a heater holds the dark fringe
- **Bright port:** edge coupler to a monitor PD for the fringe lock
- **Dark port:** SiN amplifier ring (phase-sensitive, gain G), second pump filter, edge coupler
- **Detection:** balanced homodyne of the dark port against a local oscillator tapped from the same laser
- **Target:** at least 3 dB lower phase noise than the same chip with a coherent probe

**Repository layout**

- `params.py`: all shared numbers (losses before and after the amplifier, gain range). Change values here only.
- `part1_source_baseline/`: base code for the shot-noise baseline and the squeezed source
- `part2_components/`: components and architecture (efficiency budget, dark-fringe readout, amplifier gain, coupling-loss tolerance, fringe lock, cost table)
- `part3_performance/`: base code for the performance model (loss, jitter, amplifier)
- `docs/`: architecture diagram and the original proposal

**Run**

```
pip install -r requirements.txt
cd part1_source_baseline && python3 part1_source_baseline.py
cd ../part2_components && python3 part2_components.py
cd ../part3_performance && python3 part3_performance.py
```

**Status**

- Shared parameters for the new architecture are set.
- Part 2 is in progress.
- Parts 1 and 3 have base code to build on.
- Still to do: slides, the architecture animation, the recorded presentation, and an interactive demo once the project is done.

**Main references**

1. Y. Zhang et al., "Squeezed light from a nanophotonic molecule," Nature Communications 12, 2233 (2021)
2. H. S. Stokowski et al., "Integrated quantum optical phase sensor," Nature Communications (2023)
3. Y. Lei, C. Cui, Y. Li, H. K. Tsang and Z. Y. Ou, "On-chip Quantum Measurement of Squeezing Generated from a Silicon Nitride Micro-ring Resonator," arXiv:2608.03402

**Other references**

- V. D. Vaidya et al., Science Advances 6, eaba9186 (2020)
- R. Nehra et al., Science 377, 1333 (2022)
- J. Aasi et al., Nature Photonics 7, 613 (2013)
- D. Ganapathy et al., Physical Review X 13, 041021 (2023)
- C. M. Caves, Physical Review D 23, 1693 (1981)
- B. J. Lawrie et al., ACS Photonics 6, 1307 (2019)
