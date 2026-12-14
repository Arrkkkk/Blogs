"""
Toy model collapse: fit a Gaussian, sample from the fit, refit, repeat.

Two regimes, same starting data:
  replace    - each generation trains ONLY on the previous model's samples
  accumulate - each generation trains on the real data plus ALL synthetic
               samples produced so far

Writes images/03_gaussian_generations.png and images/05_replace_vs_accumulate_chart.png
and prints the numbers quoted in the post.
"""
import json
import numpy as np
from math import erf, sqrt
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SEED = 2026
N = 100            # samples drawn per generation
GENS = 1000        # generations
RUNS = 200         # independent repetitions
TAIL = 3.0         # "rare event" threshold: |x| > 3

rng = np.random.default_rng(SEED)
real = rng.normal(0.0, 1.0, size=(RUNS, N))   # generation-0 human data, shared by both regimes

def tail_prob(mu, sigma, t=TAIL):
    from scipy.stats import norm
    return norm.cdf((-t - mu) / sigma) + norm.sf((t - mu) / sigma)

# ---------- replace ----------
sig_rep = np.empty((GENS + 1, RUNS)); mu_rep = np.empty_like(sig_rep)
data = real.copy()
for g in range(GENS + 1):
    mu = data.mean(axis=1); sd = data.std(axis=1, ddof=1)   # unbiased variance estimate
    mu_rep[g], sig_rep[g] = mu, sd
    data = mu[:, None] + sd[:, None] * rng.standard_normal((RUNS, N))

# ---------- accumulate ----------
sig_acc = np.empty((GENS + 1, RUNS)); mu_acc = np.empty_like(sig_acc)
s1 = real.sum(axis=1); s2 = (real ** 2).sum(axis=1); cnt = N
for g in range(GENS + 1):
    mu = s1 / cnt
    sd = np.sqrt((s2 - cnt * mu ** 2) / (cnt - 1))
    mu_acc[g], sig_acc[g] = mu, sd
    new = mu[:, None] + sd[:, None] * rng.standard_normal((RUNS, N))
    s1 += new.sum(axis=1); s2 += (new ** 2).sum(axis=1); cnt += N

tail_rep = tail_prob(mu_rep, sig_rep); tail_acc = tail_prob(mu_acc, sig_acc)
true_tail = float(tail_prob(0.0, 1.0))

def q(a, p): return np.percentile(a, p, axis=1)

summary = {"true_tail_prob": true_tail}
for g in [0, 10, 100, 300, 500, 1000]:
    summary[f"gen{g}"] = {
        "replace_sigma_median": float(np.median(sig_rep[g])),
        "replace_sigma_p10": float(q(sig_rep, 10)[g]),
        "replace_sigma_p90": float(q(sig_rep, 90)[g]),
        "accumulate_sigma_median": float(np.median(sig_acc[g])),
        "accumulate_sigma_p10": float(q(sig_acc, 10)[g]),
        "accumulate_sigma_p90": float(q(sig_acc, 90)[g]),
        "replace_tail_median": float(np.median(tail_rep[g])),
        "accumulate_tail_median": float(np.median(tail_acc[g])),
        "replace_frac_runs_sigma_below_0.5": float((sig_rep[g] < 0.5).mean()),
        "replace_frac_runs_sigma_below_0.1": float((sig_rep[g] < 0.1).mean()),
    }
print(json.dumps(summary, indent=2))

# ---------- styling ----------
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE = "#257de0", "#f47230"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "text.color": TEXT,
    "axes.labelcolor": TEXT, "xtick.color": TEXT2, "ytick.color": TEXT2,
    "axes.edgecolor": "#bdbdbd", "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
})

# ---------- Figure A: one replace run, the actual samples at selected generations ----------
final = sig_rep[GENS]
run = int(np.argsort(final)[RUNS // 2])        # the run with the median final sigma
# regenerate that run's samples deterministically for plotting (same fitted mu/sigma, fresh draws)
prng = np.random.default_rng(SEED + 1)
gens_show = [0, 25, 50, 100, 200, 300, 500, 1000]
fig, ax = plt.subplots(figsize=(7.2, 4.6), dpi=200)
for side in (-1, 1):
    ax.axvspan(side * 3, side * 4.2, color="#f2f2f2", zorder=0, lw=0)
for row, g in enumerate(gens_show):
    if g == 0:
        pts = real[run]
    else:
        pts = mu_rep[g, run] + sig_rep[g, run] * prng.standard_normal(N)
    yv = row + prng.uniform(-0.18, 0.18, N)
    ax.scatter(pts, yv, s=9, color=BLUE, alpha=0.75, lw=0)
    n_tail = int((np.abs(pts) > TAIL).sum())
    ax.text(4.35, row, f"σ = {sig_rep[g, run]:.2f}", va="center", fontsize=9, color=TEXT)
ax.set_yticks(range(len(gens_show)))
ax.set_yticklabels([("human data" if g == 0 else f"model {g}") for g in gens_show])
ax.invert_yaxis()
ax.set_xlim(-4.2, 4.2)
ax.grid(axis="y", visible=False)
ax.text(-3.6, -0.6, "rare\n|x| > 3", ha="center", va="center", fontsize=8.5, color=TEXT2)
ax.text(3.6, -0.6, "rare\n|x| > 3", ha="center", va="center", fontsize=8.5, color=TEXT2)
ax.set_ylim(len(gens_show) - 0.5, -1.1)
ax.set_xlabel("Value (true distribution: mean 0, σ 1)")
fig.suptitle("Each model trained only on the previous model's samples", x=0.01, ha="left", fontsize=12, color=TEXT)
fig.text(0.01, 0.005, f"Simulated. One run (median final σ of {RUNS}), replace regime. Dots: 100 samples from each model. Seed {SEED}.",
         fontsize=7.2, color=TEXT2)
fig.tight_layout(rect=(0, 0.03, 0.93, 0.97))
fig.savefig("images/03_gaussian_generations.png")
plt.close(fig)

# ---------- Figure B: replace vs accumulate, sigma and tail mass ----------
gen_axis = np.arange(GENS + 1)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.6, 4.2), dpi=200)
for arr, c, name in [(sig_rep, BLUE, "Replace"), (sig_acc, ORANGE, "Accumulate")]:
    a1.fill_between(gen_axis, q(arr, 25), q(arr, 75), color=c, alpha=0.15, lw=0)
    a1.plot(gen_axis, np.median(arr, axis=1), color=c, lw=2)
a1.axhline(1.0, color=TEXT2, lw=1.2, ls="--")
a1.text(GENS, 1.04, "true σ = 1", ha="right", color=TEXT2, fontsize=9)
a1.text(GENS * 0.98, np.median(sig_acc[GENS]) - 0.12, "Accumulate", ha="right", color=TEXT, fontsize=10, weight="bold")
a1.text(GENS * 0.98, np.median(sig_rep[GENS]) + 0.06, "Replace", ha="right", color=TEXT, fontsize=10, weight="bold")
a1.set_ylim(0, 1.45); a1.set_xlim(0, GENS)
a1.set_xlabel("Generation"); a1.set_ylabel("Fitted spread (σ)")
a1.set_title("Spread of the fitted model", loc="left", fontsize=11.5)

for arr, c in [(tail_rep, BLUE), (tail_acc, ORANGE)]:
    a2.fill_between(gen_axis, np.clip(q(arr, 25), 1e-12, None), q(arr, 75), color=c, alpha=0.15, lw=0)
    a2.plot(gen_axis, np.clip(np.median(arr, axis=1), 1e-12, None), color=c, lw=2)
a2.axhline(true_tail, color=TEXT2, lw=1.2, ls="--")
a2.set_yscale("log"); a2.set_ylim(1e-9, 1e-1); a2.set_xlim(0, GENS)
a2.text(GENS, true_tail * 1.6, f"true P(|x|>3) ≈ {true_tail:.4f}", ha="right", color=TEXT2, fontsize=9)
a2.text(GENS * 0.98, np.median(tail_acc[GENS]) / 4, "Accumulate", ha="right", color=TEXT, fontsize=10, weight="bold")
idx = 120
a2.text(idx + 25, max(np.median(tail_rep[idx]), 1e-9) * 2, "Replace", color=TEXT, fontsize=10, weight="bold")
a2.set_xlabel("Generation"); a2.set_ylabel("Chance of a rare event, P(|x| > 3)")
a2.set_title("How often the model produces a 'rare' value", loc="left", fontsize=11.5)

fig.text(0.01, 0.005, f"Simulated. Lines: median of {RUNS} runs; bands: middle 50% of runs. {N} new samples per generation. Seed {SEED}.",
         fontsize=7.5, color=TEXT2)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig("images/05_replace_vs_accumulate_chart.png")
plt.close(fig)
print("representative run:", run, "sigma at shown gens:", [round(float(sig_rep[g, run]),3) for g in [0,25,50,100,200,300,500,1000]], "mu final", float(mu_rep[GENS, run]))
med = np.median(tail_rep, axis=1)
for thr in [1e-4, 1e-6, 1e-9]:
    print("median replace tail first below", thr, "at gen", int(np.argmax(med < thr)))
print("accumulate sigma iqr gen1000", float(q(sig_acc,25)[GENS]), float(q(sig_acc,75)[GENS]))
print("replace sigma iqr gen1000", float(q(sig_rep,25)[GENS]), float(q(sig_rep,75)[GENS]))
print("corr gen0 vs gen1000 accumulate sigma", float(np.corrcoef(sig_acc[0], sig_acc[GENS])[0,1]))
