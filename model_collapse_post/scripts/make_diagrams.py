"""
Builds the three non-chart illustrations for the post:
  images/01_photocopy_generations.png    - a page copied from its own copy, repeatedly
  images/02_recursive_training_loop.png  - human data -> model 1 -> synthetic data -> model 2 -> ...
  images/04_replace_vs_accumulate_diagram.png
"""
import io
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

TEXT, TEXT2 = "#191919", "#666666"
BLUE, ORANGE = "#257de0", "#f47230"
BLUE_L, ORANGE_L, GRAY_L = "#e3effc", "#fde8dc", "#f2f2f2"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"

# ------------------------------------------------------------------ 1. photocopy strip
W, H = 420, 540
def original_page():
    im = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(im)
    d.text((28, 26), "Field notes", font=ImageFont.truetype(SERIF, 30), fill=0)
    body = ImageFont.truetype(SERIF, 15)
    lines = ["Most birds here are sparrows.", "Some are pigeons, a few crows.",
             "Once, a hoopoe: orange crest,", "striped wings, gone in seconds.",
             "Nobody believed me."]
    for i, ln in enumerate(lines):
        d.text((28, 80 + i * 24), ln, font=body, fill=0)
    # a small bar chart: common things tall, rare things short
    base, x0 = 470, 50
    heights = [190, 120, 70, 14]
    labels = ["sparrow", "pigeon", "crow", "hoopoe"]
    small = ImageFont.truetype(SANS, 12)
    for i, (h, lab) in enumerate(zip(heights, labels)):
        x = x0 + i * 85
        d.rectangle([x, base - h, x + 50, base], fill=60)
        d.text((x - 2, base + 8), lab, font=small, fill=0)
    d.line([40, base, 380, base], fill=0, width=2)
    return im

def photocopy(im, rng):
    # each pass: slight misregistration, optical blur, contrast push, toner noise, lossy save
    im = im.rotate(rng.uniform(-0.6, 0.6), resample=Image.BICUBIC, fillcolor=255,
                   translate=(rng.uniform(-1, 1), rng.uniform(-1, 1)))
    im = im.filter(ImageFilter.GaussianBlur(0.55))
    a = np.asarray(im).astype(np.float32)
    a = (a - 128) * 1.07 + 128 + 4            # contrast up, slightly lighter: faint strokes wash out
    a += rng.normal(0, 5, a.shape)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=60); buf.seek(0)
    return Image.open(buf).convert("L")

rng = np.random.default_rng(7)
page = original_page()
keep = {0: page}
cur = page
for k in range(1, 41):
    cur = photocopy(cur, rng)
    if k in (3, 12, 40):
        keep[k] = cur

pad, label_h = 24, 46
strip = Image.new("RGB", (4 * W + 5 * pad, H + label_h + 2 * pad), "white")
d = ImageDraw.Draw(strip)
lab_font = ImageFont.truetype(SANS_B, 22)
for i, (k, im) in enumerate(keep.items()):
    x = pad + i * (W + pad)
    strip.paste(im.convert("RGB"), (x, pad))
    d.rectangle([x, pad, x + W - 1, pad + H - 1], outline="#bdbdbd", width=2)
    txt = "Original" if k == 0 else f"Copy {k}"
    d.text((x + W // 2, pad + H + 12), txt, font=lab_font, fill=TEXT, anchor="mt")
strip.save("images/01_photocopy_generations.png")

# ------------------------------------------------------------------ helpers for diagrams
def box(ax, x, y, w, h, text, fc, ec, fs=11, bold=False, tc=TEXT):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=fc, ec=ec, lw=1.6))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, color=tc,
            weight="bold" if bold else "normal", linespacing=1.3)

def arrow(ax, p, q, color=TEXT2, rad=0.0, lw=1.6, ls="-"):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=14,
                                 color=color, lw=lw, ls=ls,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=2, shrinkB=2))

plt.rcParams.update({"font.family": "DejaVu Sans"})

# ------------------------------------------------------------------ 2. recursive loop
fig, ax = plt.subplots(figsize=(9.6, 3.6), dpi=200)
ax.set_xlim(0, 12); ax.set_ylim(0, 4.4); ax.axis("off")
ys, yd = 3.0, 1.15
cols = [1.1, 3.6, 6.1, 8.6]
box(ax, cols[0], ys, 1.9, 0.95, "Human data\n(the real world)", GRAY_L, TEXT2, bold=True)
for i, x in enumerate(cols[1:], start=1):
    box(ax, x, ys, 1.6, 0.85, f"Model {i}", BLUE_L, BLUE, bold=True)
    box(ax, x, yd, 1.9, 0.85, f"Synthetic data {i}", ORANGE_L, ORANGE)
    arrow(ax, (x, ys - 0.45), (x, yd + 0.45))          # model generates data
arrow(ax, (cols[0] + 0.97, ys), (cols[1] - 0.82, ys))  # human data trains model 1
for a, b in zip(cols[1:-1], cols[2:]):
    arrow(ax, (a + 0.97, yd + 0.2), (b - 0.82, ys - 0.25), rad=0.0)  # synthetic trains next model
ax.text(10.35, ys, "· · ·", fontsize=18, color=TEXT2, ha="center", va="center")
ax.text(10.35, yd, "· · ·", fontsize=18, color=TEXT2, ha="center", va="center")
ax.text(cols[1] + 0.12, 2.05, "generates", fontsize=9, color=TEXT2, ha="left", va="center")
ax.text((cols[1] + cols[2]) / 2 + 0.55, 1.75, "trains", fontsize=9, color=TEXT2, ha="center", rotation=0)
ax.text(0.05, 4.2, "The recursive loop: each model learns from what the last one wrote",
        fontsize=12.5, color=TEXT, ha="left", va="center")
fig.tight_layout()
fig.savefig("images/02_recursive_training_loop.png")
plt.close(fig)

# ------------------------------------------------------------------ 4. replace vs accumulate
fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.6), dpi=200)
for ax in axes:
    ax.set_xlim(0, 6); ax.set_ylim(0, 5.4); ax.axis("off")

def stack(ax, x, y_top, blocks, w=1.25, h=0.42, gap=0.06):
    y = y_top
    for name, kind in blocks:
        fc, ec = (GRAY_L, TEXT2) if kind == "real" else (ORANGE_L, ORANGE)
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h), w, h,
                                    boxstyle="round,pad=0.0,rounding_size=0.06",
                                    fc=fc, ec=ec, lw=1.3))
        ax.text(x, y - h / 2, name, ha="center", va="center", fontsize=9, color=TEXT)
        y -= h + gap
    return y

xs = [1.0, 3.0, 5.0]
# Replace
a = axes[0]
a.text(0.0, 5.15, "Replace", fontsize=13, weight="bold", color=TEXT)
a.text(0.0, 4.75, "Each model sees only the last model's output", fontsize=9.5, color=TEXT2)
sets = [[("Human", "real")], [("Synth 1", "syn")], [("Synth 2", "syn")]]
for i, (x, blocks) in enumerate(zip(xs, sets)):
    stack(a, x, 4.2, blocks)
    box(a, x, 1.2, 1.25, 0.6, f"Model {i + 1}", BLUE_L, BLUE, fs=10, bold=True)
    arrow(a, (x, 3.72), (x, 1.52))
    if i < 2:
        arrow(a, (x + 0.65, 1.3), (xs[i + 1] - 0.65, 4.0), color=ORANGE, rad=-0.15, ls="--")
a.text(3.0, 0.35, "Real data is thrown away after round 1.\nErrors compound; tails vanish.",
       ha="center", fontsize=9.5, color=TEXT)

# Accumulate
a = axes[1]
a.text(0.0, 5.15, "Accumulate", fontsize=13, weight="bold", color=TEXT)
a.text(0.0, 4.75, "Each model sees everything collected so far", fontsize=9.5, color=TEXT2)
sets = [[("Human", "real")],
        [("Human", "real"), ("Synth 1", "syn")],
        [("Human", "real"), ("Synth 1", "syn"), ("Synth 2", "syn")]]
for i, (x, blocks) in enumerate(zip(xs, sets)):
    bottom = stack(a, x, 4.2, blocks)
    box(a, x, 1.2, 1.25, 0.6, f"Model {i + 1}", BLUE_L, BLUE, fs=10, bold=True)
    arrow(a, (x, bottom + 0.04), (x, 1.52))
    if i < 2:
        arrow(a, (x + 0.65, 1.3), (xs[i + 1] - 0.65, 4.2 - 0.48 * (i + 1) - 0.2), color=ORANGE, rad=-0.15, ls="--")
a.text(3.0, 0.35, "Real data is never discarded.\nError stays bounded (in the studied settings).",
       ha="center", fontsize=9.5, color=TEXT)

fig.text(0.5, 0.01, "Grey = human data   ·   Orange = model-generated data   ·   Dashed arrow = model writes the next batch",
         ha="center", fontsize=8.5, color=TEXT2)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig("images/04_replace_vs_accumulate_diagram.png")
plt.close(fig)
print("done")
