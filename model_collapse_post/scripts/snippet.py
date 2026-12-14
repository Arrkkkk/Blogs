import numpy as np

rng = np.random.default_rng(2026)
RUNS, N, GENS = 200, 100, 1000
real = rng.normal(0, 1, size=(RUNS, N))          # the "human" data

# Replace: each model sees only the previous model's samples
data, rep = real.copy(), []
for g in range(GENS + 1):
    mu, sd = data.mean(1), data.std(1, ddof=1)
    rep.append(np.median(sd))
    data = mu[:, None] + sd[:, None] * rng.standard_normal((RUNS, N))

# Accumulate: each model sees the real data plus all synthetic data so far
pool, acc = [real], []
for g in range(GENS + 1):
    allx = np.concatenate(pool, axis=1)
    mu, sd = allx.mean(1), allx.std(1, ddof=1)
    acc.append(np.median(sd))
    pool.append(mu[:, None] + sd[:, None] * rng.standard_normal((RUNS, N)))

for g in (0, 10, 100, 500, 1000):
    print(f"gen {g:>4}: replace sigma = {rep[g]:.3f}   accumulate sigma = {acc[g]:.3f}")
