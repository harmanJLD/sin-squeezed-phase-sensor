**Part 1: the problem, the baseline and the quantum source (base code)**

Base code to build on. It reads all numbers from `../params.py`.

**What's here**

- `coherent_limit(P)`: shot-noise phase sensitivity, sqrt(h*nu/P)
- `squeezed_limit(P, V)`: the same with squeezed vacuum in the dark port, lossless
- `measured_variance(V_s, eta)`: squeezing after loss, V = eta*V_s + (1 - eta)
- Zero-loss check (eta = 1 gives back the full 8 dB)
- One plot: coherent vs squeezed sensitivity vs probe power, with the 1 mW cap

**Run**

```
python3 part1_source_baseline.py
```
