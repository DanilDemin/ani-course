"""Build figures for the Topic 8 report."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = Path(__file__).resolve().parent.parent
FIG = BASE / "figures"
FIG.mkdir(exist_ok=True)
GT = json.loads((BASE / "data" / "ground_truth.json").read_text(encoding="utf-8"))

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "figure.dpi": 160,
    "savefig.bbox": "tight",
})

C_TRAIN = "#1f4e79"
C_TRUE = "#c0392b"
C_TEST = "#e67e22"


def fig1():
    tr = GT["box1"]["train"]
    te = GT["box1"]["test"]
    xs_tr = [p["x"] for p in tr]
    ys_tr = [p["y"] for p in tr]

    x1 = np.linspace(0, 5, 200)
    y1 = 2 * x1 + 0.5 * x1 ** 2
    x2 = np.linspace(5, 16, 200)
    y2 = x2 + 17.5

    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.plot(x1, y1, color=C_TRUE, lw=2.2, label=r"истина: $y=2x+0.5x^2$, $x\leq 5$")
    ax.plot(x2, y2, color=C_TRUE, lw=2.2, ls="-", label=r"истина: $y=x+17.5$, $x>5$")
    ax.axvline(5, color="gray", ls="--", lw=1, alpha=0.8)
    ax.text(5.15, 2, "смена режима\nx = 5", fontsize=8, color="dimgray")
    ax.scatter(xs_tr, ys_tr, s=38, color=C_TRAIN, zorder=5, label="обучающие точки")
    ax.scatter([p["x"] for p in te], [p["y_true"] for p in te], s=85, marker="*",
               color=C_TEST, edgecolor="black", linewidth=0.5, zorder=6, label="контроль (истина)")
    for p in te:
        ax.annotate(p["id"], (p["x"], p["y_true"]), textcoords="offset points",
                    xytext=(4, 7), fontsize=8)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title("Система 1: кусочно-заданный «чёрный ящик»")
    ax.legend(fontsize=8.5, loc="upper left")
    fig.savefig(FIG / "fig1_system1.png")
    plt.close(fig)


def fig2():
    tr = GT["box2"]["train"]
    te = GT["box2"]["test"]
    fig, ax = plt.subplots(figsize=(7.2, 5.6))
    a_line = np.linspace(0, 10.5, 200)
    ax.plot(a_line, a_line / 2, color=C_TRUE, lw=2, label=r"граница $a=2b$ (при $a>2b$: $y=-1$)")
    ax.fill_between(a_line, 0, a_line / 2, color=C_TRUE, alpha=0.07, label=r"область $a>2b$")
    ax.set_xlim(-0.5, 10.5)
    ax.set_ylim(-0.5, 10.5)

    normal = [p for p in tr if p["y"] != -1]
    special = [p for p in tr if p["y"] == -1]
    ax.scatter([p["a"] for p in normal], [p["b"] for p in normal], s=42, color=C_TRAIN,
               label="обучение: обычная ветвь")
    ax.scatter([p["a"] for p in special], [p["b"] for p in special], s=58, marker="X",
               color="#8e44ad", label="обучение: y = −1")
    ax.scatter([p["a"] for p in te], [p["b"] for p in te], s=90, marker="*",
               color=C_TEST, edgecolor="black", linewidth=0.5, label="контроль")
    for p in te:
        ax.annotate(p["id"], (p["a"], p["b"]), textcoords="offset points",
                    xytext=(5, 3), fontsize=8)
    for p in special:
        ax.annotate(f"({p['a']},{p['b']})", (p["a"], p["b"]), textcoords="offset points",
                    xytext=(4, 4), fontsize=7, color="#8e44ad")
    ax.set_xlabel("a")
    ax.set_ylabel("b")
    ax.set_title("Система 2: правило $y=-1$ при $a>2b$, иначе $2\\max(a,b)+\\min(a,b)$")
    ax.legend(fontsize=8, loc="upper left")
    fig.savefig(FIG / "fig2_system2.png")
    plt.close(fig)


def fig3():
    tr = GT["box3"]["train"]
    te = GT["box3"]["test"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.4),
                                   gridspec_kw={"width_ratios": [1.25, 1]})
    u_line = np.linspace(0, 7.5, 100)
    ax1.plot(u_line, 2 * u_line, color=C_TRUE, lw=2,
             label=r"многообразие обучения $v=2u$")
    ax1.scatter([p["u"] for p in tr], [p["v"] for p in tr], s=42, color=C_TRAIN,
                label="обучение (v = 2u)")
    ax1.scatter([p["u"] for p in te], [p["v"] for p in te], s=95, marker="*",
                color=C_TEST, edgecolor="black", linewidth=0.5, label="контроль")
    for p in te:
        ax1.annotate(p["id"], (p["u"], p["v"]), textcoords="offset points",
                     xytext=(5, 4), fontsize=8)
    ax1.set_xlim(-0.3, 8)
    ax1.set_ylim(-0.5, 16)
    ax1.set_xlabel("u")
    ax1.set_ylabel("v")
    ax1.set_title("Система 3: коллинеарность входов")
    ax1.legend(fontsize=8, loc="upper left")

    labels = ["5u", "2.5v", "u+2v"]
    t2 = [20, 5, 8]
    t3 = [10, 25, 22]
    x = np.arange(len(labels))
    w = 0.36
    ax2.bar(x - w / 2, t2, w, label="B3_T2 (4,2)", color="#2471a3")
    ax2.bar(x + w / 2, t3, w, label="B3_T3 (2,10)", color="#e67e22")
    for i in range(len(labels)):
        ax2.text(x[i] - w / 2, t2[i] + 0.4, str(t2[i]), ha="center", fontsize=8)
        ax2.text(x[i] + w / 2, t3[i] + 0.4, str(t3[i]), ha="center", fontsize=8)
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels)
    ax2.set_ylabel("прогноз y")
    ax2.set_title("Одинаковые на обучении — разные на контроле")
    ax2.legend(fontsize=8)
    fig.savefig(FIG / "fig3_system3.png")
    plt.close(fig)


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    print("Figures written to", FIG)
