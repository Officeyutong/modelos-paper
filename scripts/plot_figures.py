#!/usr/bin/env python3
"""Generate publication-quality USENIX/OSDI vector PDF figures from verified ModelOS receipts.

All values correspond strictly to committed receipts in yunwei37/modelos (as of 2026-12-05 05:00Z).
Pending external baselines are omitted rather than estimated.
"""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent.parent / "figures"
OUT.mkdir(parents=True, exist_ok=True)

# USENIX/OSDI clean publication typography & colorblind-safe Okabe-Ito palette
plt.rcParams.update({
    "font.family": "serif",
    "font.size": 8.5,
    "axes.titlesize": 9.0,
    "axes.labelsize": 8.5,
    "xtick.labelsize": 7.8,
    "ytick.labelsize": 7.8,
    "legend.fontsize": 7.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})

C_MODELOS = "#0072B2"   # Strong blue
C_BEST = "#56B4E9"      # Sky blue
C_BASE1 = "#D55E00"     # Vermillion
C_BASE2 = "#E69F00"     # Orange
C_BASE3 = "#009E73"     # Bluish green
C_GRAY = "#7F7F7F"


def plot_rq2_cold_and_activation():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.8, 2.35), dpi=300)

    # Panel A: Cold Start (QEMU -> first token, 128/1, log scale)
    labels = ["27B\nModelOS", "27B\nllama.cpp", "27B\nvLLM", "Flash\nModelOS", "Flash\nllama.cpp"]
    vals = [9.475, 36.241, 678.479, 20.241, 50.714]
    colors = [C_MODELOS, C_BASE1, C_BASE2, C_MODELOS, C_BASE1]
    x = np.arange(len(labels))
    bars = ax1.bar(x, vals, width=0.58, color=colors, edgecolor="black", linewidth=0.5)
    ax1.set_yscale("log")
    ax1.set_ylim(3, 1800)
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels)
    ax1.set_ylabel("Cold Start Latency (s, log)")
    ax1.set_title("(a) Cold Start (QEMU to First Token)")
    for b, v in zip(bars, vals):
        ax1.text(b.get_x() + b.get_width() / 2, v * 1.15, f"{v:.1f}s" if v >= 10 else f"{v:.2f}s",
                 ha="center", va="bottom", fontsize=7.0, fontweight="bold")
    ax1.axvline(2.5, color="#BBBBBB", linestyle=":", linewidth=0.9)

    # Panel B: Activation / Park-Wake (log scale)
    labels2 = ["27B\nPark", "27B\nWake→Ready", "27B\nWake→Tok", "Flash\nPark", "Flash\nWake→Ready", "Flash\nStrata Fresh"]
    vals2 = [0.057, 0.781, 1.059, 0.054, 0.104, 31.082]
    colors2 = [C_BEST, C_MODELOS, C_MODELOS, C_BEST, C_MODELOS, C_BASE1]
    x2 = np.arange(len(labels2))
    bars2 = ax2.bar(x2, vals2, width=0.58, color=colors2, edgecolor="black", linewidth=0.5)
    ax2.set_yscale("log")
    ax2.set_ylim(0.02, 120)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(labels2, fontsize=6.9)
    ax2.set_ylabel("Transition Latency (s, log)")
    ax2.set_title("(b) Park & Activation Latency")
    for b, v in zip(bars2, vals2):
        lbl = f"{v*1000:.0f}ms" if v < 0.5 else f"{v:.2f}s"
        ax2.text(b.get_x() + b.get_width() / 2, v * 1.18, lbl,
                 ha="center", va="bottom", fontsize=6.8, fontweight="bold")
    ax2.axvline(2.5, color="#BBBBBB", linestyle=":", linewidth=0.9)

    fig.tight_layout(pad=0.6)
    fig.savefig(OUT / "fig_rq2_cold_act.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_rq1_slo():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.8, 2.3), dpi=300)

    # Panel A: RQ1 rate=0.125 (8 models, full window n=31) SLO attainment & models >=90%
    systems = ["ModelOS\n(19:00Z Peak)", "ModelOS\n(00:00Z Full 31/31)", "Fixed-Placement\nModelOS (Ref)"]
    slo = [77.4, 67.7, 45.2]
    colors = [C_MODELOS, C_BEST, C_GRAY]
    x = np.arange(len(systems))
    bars = ax1.bar(x, slo, width=0.52, color=colors, edgecolor="black", linewidth=0.5)
    ax1.set_ylim(0, 100)
    ax1.set_xticks(x)
    ax1.set_xticklabels(systems, fontsize=7.3)
    ax1.set_ylabel("Request SLO Attainment (%)")
    ax1.set_title("(a) RQ1 8-Model Serving (rate=0.125)")
    models_ok = ["5/8 ≥90%", "6/8 ≥90%", "5/8 ≥90%"]
    for b, v, m in zip(bars, slo, models_ok):
        ax1.text(b.get_x() + b.get_width() / 2, v + 2.0, f"{v:.1f}%\n({m})",
                 ha="center", va="bottom", fontsize=7.0, fontweight="bold")

    # Panel B: RQ1 rate=0.125 TTFT p50 & TPOT p50 comparison
    cats = ["TTFT p50 (ms)\n(lower is better)", "TPOT p50 (ms)\n(lower is better)"]
    # Plot normalized / two-bar panel with dual scale or side-by-side TTFT progression
    stages = ["Before\nDeadline/Pipe\n(14:00Z)", "Deadline +\nWake Pipe\n(19:00Z)", "Full 31/31\n(00:00Z)", "Fixed\nPlacement\n(Ref)"]
    ttft = [1436.8, 735.0, 673.8, 3004.9]
    c2 = [C_BEST, C_MODELOS, C_MODELOS, C_GRAY]
    x2 = np.arange(len(stages))
    b2 = ax2.bar(x2, ttft, width=0.55, color=c2, edgecolor="black", linewidth=0.5)
    ax2.set_ylim(0, 3600)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(stages, fontsize=6.9)
    ax2.set_ylabel("Median TTFT (ms)")
    ax2.set_title("(b) RQ1 8-Model Median TTFT")
    for b, v in zip(b2, ttft):
        ax2.text(b.get_x() + b.get_width() / 2, v + 70, f"{v:.0f}ms",
                 ha="center", va="bottom", fontsize=7.0, fontweight="bold")

    fig.tight_layout(pad=0.6)
    fig.savefig(OUT / "fig_rq1_slo.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_rq4_rq5_perf():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.8, 2.35), dpi=300)

    # Panel A: 27B AgentX TPOT p50 (ms)
    l1 = ["ModelOS\n(01:30Z)", "SGLang MTP\n+HiCache", "SGLang MTP\n(no HiCache)"]
    v1 = [9.86, 4.09, 18.21]
    c1 = [C_MODELOS, C_BASE3, C_BASE2]
    x1 = np.arange(len(l1))
    b1 = ax1.bar(x1, v1, width=0.5, color=c1, edgecolor="black", linewidth=0.5)
    ax1.set_ylim(0, 23)
    ax1.set_xticks(x1)
    ax1.set_xticklabels(l1, fontsize=7.5)
    ax1.set_ylabel("Median TPOT (ms/token)")
    ax1.set_title("(a) Qwen3.5-27B AgentX Decode (n=5)")
    for b, v in zip(b1, v1):
        ax1.text(b.get_x() + b.get_width() / 2, v + 0.5, f"{v:.2f}ms",
                 ha="center", va="bottom", fontsize=7.2, fontweight="bold")

    # Panel B: Flash AgentX TPOT p50 (ms, log) + W2 out2x-0.125 TTFT inset callout
    l2 = ["ModelOS\n(03:00Z)", "Strata\n(RQ5)", "Strata\n(W1)", "llama.cpp\n(W1)"]
    v2 = [11.97, 6.83, 10.09, 106.76]
    c2 = [C_MODELOS, C_BASE3, C_BASE2, C_BASE1]
    x2 = np.arange(len(l2))
    b2 = ax2.bar(x2, v2, width=0.52, color=c2, edgecolor="black", linewidth=0.5)
    ax2.set_yscale("log")
    ax2.set_ylim(3, 250)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(l2, fontsize=7.4)
    ax2.set_ylabel("Median TPOT (ms/token, log)")
    ax2.set_title("(b) GLM-4.7-Flash AgentX Decode (n=5)")
    for b, v in zip(b2, v2):
        ax2.text(b.get_x() + b.get_width() / 2, v * 1.15, f"{v:.2f}ms",
                 ha="center", va="bottom", fontsize=7.1, fontweight="bold")

    fig.tight_layout(pad=0.6)
    fig.savefig(OUT / "fig_rq4_rq5_perf.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_rq3_ablation():
    fig, ax = plt.subplots(figsize=(3.35, 2.25), dpi=300)

    mechs = ["2 MiB Large\nPages (TTFT)", "GPU Replayable\nFaults (TTFT)", "2 MiB Large\nPages (TPOT)"]
    on_vals = [244.56, 246.97, 12.75]
    off_vals = [625.16, 8936.23, 17.68]
    speedups = [off / on for on, off in zip(on_vals, off_vals)]

    x = np.arange(len(mechs))
    w = 0.34
    b1 = ax.bar(x - w / 2, on_vals, width=w, color=C_MODELOS, edgecolor="black", linewidth=0.5, label="Mechanism ON")
    b2 = ax.bar(x + w / 2, off_vals, width=w, color=C_BASE1, edgecolor="black", linewidth=0.5, label="Mechanism OFF")
    ax.set_yscale("log")
    ax.set_ylim(5, 25000)
    ax.set_xticks(x)
    ax.set_xticklabels(mechs, fontsize=7.2)
    ax.set_ylabel("Latency (ms, log)")
    ax.set_title("RQ3 OS-Only Mechanism Ablation (27B)")
    ax.legend(frameon=False, loc="upper right")

    for i, sp in enumerate(speedups):
        top = max(on_vals[i], off_vals[i])
        ax.text(x[i], top * 1.35, f"{sp:.2f}x", ha="center", va="bottom", fontsize=7.5, fontweight="bold", color="#111111")

    fig.tight_layout(pad=0.5)
    fig.savefig(OUT / "fig_rq3_ablation.pdf", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    plot_rq2_cold_and_activation()
    plot_rq1_slo()
    plot_rq4_rq5_perf()
    plot_rq3_ablation()
    print("Generated 4 PDF figures in", OUT)
