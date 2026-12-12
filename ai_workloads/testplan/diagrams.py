"""Method diagrams for the poster: one PNG per method in runs/summary-all/diagrams/.

    python testplan/diagrams.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon
from PIL import Image, ImageOps

OUT = Path(__file__).resolve().parent.parent / "runs" / "summary-all" / "diagrams"
INK, CLAUDE, GEMINI, OT, BENCH = "#2b2b29", "#d97757", "#4285f4", "#2a6fdb", "#3a3936"


def box(ax, x, y, w, h, text, ec=INK, fc="white", bold=False, size=12):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                ec=ec, fc=fc, lw=1.8))
    ax.text(x, y, text, ha="center", va="center", fontsize=size, color=INK, weight="bold" if bold else "normal")


def claude_icon(ax, x, y, r):
    """Stylized Claude mark: orange starburst of rounded rays."""
    rng = np.random.default_rng(3)
    for k in range(12):
        a = 2 * np.pi * k / 12 + 0.1
        ln = r * (0.8 + 0.2 * rng.random())
        ax.plot([x + 0.12 * r * np.cos(a), x + ln * np.cos(a)], [y + 0.12 * r * np.sin(a), y + ln * np.sin(a)],
                color=CLAUDE, lw=2.6, solid_capstyle="round")


def gemini_icon(ax, x, y, r):
    """Stylized Gemini mark: blue four-pointed star with concave sides."""
    t = np.linspace(0, 2 * np.pi, 200)
    ax.add_patch(Polygon(np.c_[x + r * np.cos(t) ** 3, y + r * np.sin(t) ** 3], closed=True, fc=GEMINI, ec="none"))


def llm(ax, x, y, w, h, gemini=True, title="LLM"):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                ec=CLAUDE, fc="#fbeee8", lw=2))
    ax.text(x, y + 0.2 * h, title, ha="center", va="center", fontsize=13, weight="bold", color=INK)
    ry, r = y - 0.18 * h, 0.15
    if gemini:
        claude_icon(ax, x - 1.15, ry, r)
        ax.text(x - 0.93, ry, "Claude", ha="left", va="center", fontsize=12, color=CLAUDE, weight="bold")
        ax.text(x + 0.03, ry, "/", ha="center", va="center", fontsize=12, color=INK)   # Claude / Gemini: either one
        gemini_icon(ax, x + 0.25, ry, r)
        ax.text(x + 0.47, ry, "Gemini", ha="left", va="center", fontsize=12, color=GEMINI, weight="bold")
    else:
        claude_icon(ax, x - 0.5, ry, r)
        ax.text(x - 0.28, ry, "Claude", ha="left", va="center", fontsize=12, color=CLAUDE, weight="bold")


def arrow(ax, a, b, text="", dashed=False, rad=0.0, off=(0, 0.13)):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=18, lw=1.6, color=INK,
                                 ls="--" if dashed else "-", connectionstyle=f"arc3,rad={rad}"))
    if text:
        ax.text((a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1], text, ha="center", va="center", fontsize=10.5,
                color=INK)


def fig(w, h):
    f, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    return f, ax


def save(f, name):
    f.savefig(OUT / name, dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(f)
    im = Image.open(OUT / name).convert("RGB")                  # crop the empty margins of the drawing area
    x0, y0, x1, y1 = ImageOps.invert(im).getbbox()
    im.crop((max(x0 - 10, 0), max(y0 - 10, 0), x1 + 10, y1 + 10)).save(OUT / name)


OUT.mkdir(parents=True, exist_ok=True)
H = 1.0                                               # box height

# LLM restrict: one call, then plain OpenTuner on the narrowed space
f, ax = fig(14, 3.4)
box(ax, 1.25, 1.5, 2.3, 1.3, "objective\nworkload\nsystem\nparameter space")
llm(ax, 4.55, 1.5, 2.8, H, title="LLM-restrict")
box(ax, 7.75, 1.5, 2.3, H, "narrowed space\n(pinned values,\nsmaller ranges)")
box(ax, 10.6, 1.5, 1.8, H, "OpenTuner", ec=OT, bold=True)
box(ax, 13.05, 1.5, 1.7, H, "benchmark", ec=BENCH)
arrow(ax, (2.45, 1.5), (3.1, 1.5))
arrow(ax, (6.0, 1.5), (6.55, 1.5), "1 call", off=(0, 0.2))
arrow(ax, (8.95, 1.5), (9.65, 1.5))
arrow(ax, (11.55, 1.7), (12.15, 1.7))
arrow(ax, (12.15, 1.3), (11.55, 1.3))
arrow(ax, (10.6, 2.15), (4.45, 2.15), "history, after x% of the budget", dashed=True, rad=0.25, off=(0, 0.95))
save(f, "restrict.png")

# LLM search technique: OpenTuner drives the search; the LLM is one more technique next to the 4 default ones
# (AUCBanditMetaTechniqueA: DE, 2 greedy mutations, Nelder-Mead; see run_llm_search.py)
f, ax = fig(11.4, 3.9)
box(ax, 1.25, 2.55, 2.3, 1.3, "objective\nworkload\nsystem\nparameter space")
ax.add_patch(FancyBboxPatch((3.1, 0.2), 5.4, 3.5, boxstyle="round,pad=0.02,rounding_size=0.15", ec=OT, fc="#f3f7fd", lw=2))
ax.text(3.3, 3.42, "OpenTuner", ha="left", va="center", fontsize=13, weight="bold", color=OT)
box(ax, 5.0, 2.55, 2.6, 1.0, "search driver\n(results database)")
ax.add_patch(FancyBboxPatch((4.75 - 1.3, 0.95 - 0.6), 2.6, 1.2, boxstyle="round,pad=0.02,rounding_size=0.12",
                            ec=CLAUDE, fc="#fbeee8", lw=2))                  # compact LLM box: Claude / Gemini
ax.text(4.75, 1.19, "LLM-search", ha="center", va="center", fontsize=13, weight="bold", color=INK)
claude_icon(ax, 3.76, 0.73, 0.12)
ax.text(3.95, 0.73, "Claude", ha="left", va="center", fontsize=10.5, color=CLAUDE, weight="bold")
ax.text(4.8, 0.73, "/", ha="center", va="center", fontsize=10.5, color=INK)
gemini_icon(ax, 4.98, 0.73, 0.12)
ax.text(5.15, 0.73, "Gemini", ha="left", va="center", fontsize=10.5, color=GEMINI, weight="bold")
for x in (6.6, 7.05, 7.5, 7.95):
    ax.add_patch(FancyBboxPatch((x - 0.15, 0.8), 0.3, 0.75, boxstyle="round,pad=0.02,rounding_size=0.06", ec=INK,
                                fc="white", lw=1.4))
    ax.plot([5.9, x], [2.05, 1.6], color=INK, lw=1.0, alpha=0.6)
ax.text(7.27, 0.5, "default search\ntechniques", ha="center", va="center", fontsize=10.5, color=INK)
arrow(ax, (4.45, 2.0), (4.45, 1.6), "history,\nbest so far", off=(-0.75, 0))
arrow(ax, (5.15, 1.6), (5.15, 2.0), "next\nconfig", off=(0.5, 0))
box(ax, 10.55, 2.55, 1.6, 1.0, "benchmark", ec=BENCH)
arrow(ax, (2.45, 2.55), (3.65, 2.55))
arrow(ax, (6.35, 2.75), (9.7, 2.75))
ax.text(9.1, 2.97, "config", ha="center", va="center", fontsize=10.5, color=INK)   # labels outside the OpenTuner box
arrow(ax, (9.7, 2.35), (6.35, 2.35))
ax.text(9.1, 2.13, "score", ha="center", va="center", fontsize=10.5, color=INK)
save(f, "search.png")

# One-shot agent: the LLM runs the benchmark itself
f, ax = fig(9.6, 2.6)
box(ax, 1.25, 1.3, 2.3, 1.05, "objective\nsoftware\nrun script")
llm(ax, 4.45, 1.3, 2.3, H, gemini=False, title="LLM agent")
ax.text(4.45, 0.6, "in a sandbox", ha="center", va="center", fontsize=10.5, color=INK)
box(ax, 8.35, 1.3, 1.7, H, "benchmark", ec=BENCH)
arrow(ax, (2.45, 1.3), (3.25, 1.3))
arrow(ax, (5.65, 1.5), (7.45, 1.5), "config", off=(0, 0.2))
arrow(ax, (7.45, 1.1), (5.65, 1.1), "result", off=(0, -0.2))
save(f, "oneshot.png")
print(OUT)
