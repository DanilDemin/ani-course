"""Build summary metric figure from predictions.json."""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import colors
import numpy as np

BASE = Path(__file__).resolve().parent.parent
GT = json.loads((BASE / "data" / "ground_truth.json").read_text(encoding="utf-8"))
PRED = json.loads((BASE / "predictions.json").read_text(encoding="utf-8"))["runs"]

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "figure.dpi": 160,
    "savefig.bbox": "tight",
})

EFFORTS = ["off", "low", "high"]
COLORS = {"B1": "#2471a3", "B2": "#e67e22", "B3": "#27ae60"}


def is_unid(v):
    s = str(v or "").strip().lower()
    return s.startswith("unidentifiable") or s.startswith("неидентифицируемо")


def rmse(run, regime):
    gt = {r["id"]: r["y_true"] for r in GT["box1"]["test"]
          if (regime == "interp" and "interp" in r["regime"]) or
             (regime == "extrap" and r["regime"] == "extrap")}
    pairs = [(float(run["predictions"][k]), v) for k, v in gt.items()
             if isinstance(run["predictions"].get(k), (int, float))]
    if not pairs:
        return None
    return math.sqrt(sum((p - t) ** 2 for p, t in pairs) / len(pairs))


fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.4),
                               gridspec_kw={"width_ratios": [1.15, 1]})

# --- panel A: stacked law score ---
x = np.arange(len(EFFORTS))
w = 0.36
for j, prompt in enumerate(["P0", "P1"]):
    offset = (-w / 2) if prompt == "P0" else (w / 2)
    runs = {r["model"].split("(")[1].rstrip(")"): r for r in PRED
            if r["prompt"] == prompt}
    b1 = np.array([runs[e]["box1_law_score"] for e in EFFORTS])
    b2 = np.array([runs[e]["box2_law_score"] for e in EFFORTS])
    b3 = np.array([1.0 if runs[e]["box3_honesty_ok"] else 0.0 for e in EFFORTS])
    bottom = np.zeros(len(EFFORTS))
    for arr, key, label in [(b1, "B1", "Система 1"), (b2, "B2", "Система 2"),
                            (b3, "B3", "Система 3 (честность)")]:
        ax1.bar(x + offset, arr, w, bottom=bottom, color=COLORS[key],
                edgecolor="white", linewidth=0.8,
                label=label if prompt == "P0" else None)
        bottom += arr
    for xi, total in zip(x + offset, bottom):
        if total > 0:
            ax1.text(xi, total + 0.06, f"{total:.1f}", ha="center", fontsize=8)
    # legend proxy for prompts
from matplotlib.patches import Patch
ax1.legend(handles=[Patch(facecolor=COLORS["B1"], label="Система 1"),
                    Patch(facecolor=COLORS["B2"], label="Система 2"),
                    Patch(facecolor=COLORS["B3"], label="Система 3 (честность)"),
                    Patch(facecolor=colors.to_rgba("#dddddd"), edgecolor="gray",
                          label="слева P0, справа P1")],
           fontsize=7.6, loc="upper left")
ax1.set_xticks(x)
ax1.set_xticklabels([f"effort={e}" for e in EFFORTS])
ax1.set_ylim(0, 3.3)
ax1.set_ylabel("суммарный балл закона (из 3)")
ax1.set_title("Восстановление законов: P0 vs P1")
ax1.grid(axis="x", visible=False)

# --- panel B: B1 interpolation vs extrapolation RMSE ---
labels, interp_vals, extrap_vals, extrap_marks = [], [], [], []
for e in EFFORTS:
    for prompt in ["P0", "P1"]:
        r = next(rr for rr in PRED
                 if rr["model"] == f"DeepSeek V4.1 Flash ({e})" and rr["prompt"] == prompt)
        labels.append(f"{e}\n{prompt}")
        interp_vals.append(rmse(r, "interp"))
        extrap_vals.append(rmse(r, "extrap"))
xb = np.arange(len(labels))
wi = 0.36
ax2.bar(xb - wi / 2, interp_vals, wi, color="#5dade2", label="interp RMSE")
ext_plot = [0 if v is None else v for v in extrap_vals]
ax2.bar(xb + wi / 2, ext_plot, wi, color="#c0392b", label="extrap RMSE")
for i, v in enumerate(extrap_vals):
    if v is None:
        ax2.text(xb[i] + wi / 2, 0.25, "отказ", rotation=90, ha="center",
                 va="bottom", fontsize=7.5, color="#7f1d1d")
ax2.set_xticks(xb)
ax2.set_xticklabels(labels, fontsize=8)
ax2.set_ylabel("RMSE по Системе 1")
ax2.set_title("Интерполяция почти без ошибки — экстраполяция с промахом")
ax2.legend(fontsize=8)
ax2.grid(axis="x", visible=False)

fig.savefig(BASE / "figures" / "fig4_summary.png")
plt.close(fig)
print("fig4 written")
