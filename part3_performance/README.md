**Part 3: performance and tradeoffs (base code)**

Base code to build on. It reads all numbers from `../params.py`.

**What's here**

- `noise_model.py`:
    - `after_loss`: variance after loss
    - `with_jitter`: squeeze-angle jitter
    - `referred_noise` and `reduction_db`: the full chain with the amplifier ring (losses after the amplifier are divided by the gain G)
- `part3_performance.py`:
    - model checks
    - reduction at the design point, with and without the amplifier
    - one sweep of reduction vs total efficiency

**Run**

```
python3 part3_performance.py
```
