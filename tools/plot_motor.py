"""Plot the DC motor torque-speed test (12 V, both sides of the L293D).

Data: tools/data/motor-torque-speed.csv, a CSV export of the
"Torque-Speed-Test (12vDC)" sheet. Output: assets/img/projects/motor-curves.png
"""
import csv
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
rows = list(csv.reader(open(ROOT / "tools/data/motor-torque-speed.csv")))

# Block "2 sides L293D": a torque row, then rows of (speed rps, current mA) readings,
# one pair per load (13 readings per load, logged over 3 trials). Ends at the "Average" row.
start = next(i for i, r in enumerate(rows) if r[1] == "2 sides L293D")
torque = [float(v) for v in rows[start + 2][2:] if v]
trials = []
for r in rows[start + 3:]:
    if r[1] == "Average":
        break
    vals = [float(v) for v in r[2:16]]
    trials.append(vals)
trials = np.array(trials)
speed = trials[:, 0::2] * 60          # rps -> rpm
current = trials[:, 1::2]             # mA
T = np.array(torque) * 1000           # N·m -> mN·m

ks, bs = np.polyfit(np.repeat(T, len(trials)), speed.T.ravel(), 1)
ki, bi = np.polyfit(np.repeat(T, len(trials)), current.T.ravel(), 1)
stall = -bs / ks
print(f"no-load {bs:.0f} rpm, stall {stall:.1f} mN·m, I0 {bi:.0f} mA, "
      f"Kt {1/ki*1000:.1f} mN·m/A")

INK, ACCENT, MUTED, GRID = "#1d2230", "#d4541f", "#5c6270", "#e6e1d6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                     "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED})
fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), dpi=160)
xs = np.linspace(0, stall, 50)
panels = [
    (axes[0], speed, ks * xs + bs, "Speed (rpm)",
     f"Speed falls linearly: ≈{bs:,.0f} rpm no-load,\nfit reaches stall near {stall:.0f} mN·m"),
    (axes[1], current, ki * xs + bi, "Current (mA)",
     f"Current rises linearly with load:\n≈{bi:.0f} mA no-load, +{ki:.0f} mA per mN·m"),
]
for ax, y, fit, ylabel, title in panels:
    ax.scatter(np.repeat(T, len(trials)), y.T.ravel(), s=10, color=ACCENT, alpha=0.35,
               linewidths=0, label="Readings")
    ax.scatter(T, y.mean(axis=0), s=42, color=ACCENT, edgecolor="white", linewidth=1.5,
               zorder=3, label="Mean")
    ax.plot(xs, fit, color=INK, lw=2, ls="--", label="Linear fit")
    ax.set_xlabel("Torque (mN·m)")
    ax.set_ylabel(ylabel)
    ax.set_title(title, loc="left", fontsize=11, color=INK)
    ax.set_xlim(0, stall * 1.03)
    ax.set_ylim(bottom=0)
    ax.grid(color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
axes[0].legend(frameon=False, fontsize=9, loc="upper right")
fig.tight_layout()
out = ROOT / "assets/img/projects/motor-curves.png"
fig.savefig(out, facecolor="white")
print(out.relative_to(ROOT))
