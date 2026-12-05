#!/usr/bin/env python3
"""Render vector PDF plots for the paper from data/results.json."""

import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data" / "results.json").read_text(encoding="utf-8"))
OUT = ROOT / "figures"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 9.2,
    "axes.titlesize": 9.5,
    "axes.labelsize": 9.2,
    "xtick.labelsize": 8.6,
    "ytick.labelsize": 8.6,
    "legend.fontsize": 8.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})

STYLE = {
    "modelos":       ("#0072B2", ""),
    "modelos_park":  ("#56B4E9", ".."),
    "baseline_a":    ("#D55E00", "//"),
    "baseline_b":    ("#E69F00", "\\\\"),
    "baseline_c":    ("#009E73", "xx"),
    "baseline_gray": ("#7F7F7F", "--"),
}


def draw_grouped_bars(ax, labels, values, groups, width=0.56):
    x = np.arange(len(labels))
    bars = []
    for i, (v, g) in enumerate(zip(values, groups)):
        col, hatch = STYLE[g]
        b = ax.bar(x[i], v, width=width, color=col, hatch=hatch,
                   edgecolor="black", linewidth=0.6)
        bars.append(b[0])
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    return bars


def plot_rq1_cold_switch():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.4, 2.48), dpi=300,
                                   gridspec_kw={"width_ratios": [1.28, 1.18]})

    d1 = DATA["rq1_cold_start_s"]
    bars = draw_grouped_bars(ax1, d1["labels"], d1["values"], d1["groups"], width=0.58)
    ax1.tick_params(axis="x", labelsize=6.8)
    ax1.set_yscale("log")
    ax1.set_ylim(3, 1900)
    ax1.set_ylabel("Cold Start Latency, s")
    ax1.set_xlabel("(a) Cold Start from Boot to First Token")
    for b, v in zip(bars, d1["values"]):
        lbl = f"{v:.0f}s" if v >= 100 else (f"{v:.1f}s" if v >= 10 else f"{v:.2f}s")
        ax1.text(b.get_x() + b.get_width() / 2, v * 1.16, lbl,
                 ha="center", va="bottom", fontsize=6.8, fontweight="bold")
    ax1.axvline(3.5, color="#BBBBBB", linestyle=":", linewidth=0.9)
    ax1.axvline(6.5, color="#BBBBBB", linestyle=":", linewidth=0.9)

    d2 = DATA["rq1_context_switch_s"]
    bars2 = draw_grouped_bars(ax2, d2["labels"], d2["values"], d2["groups"], width=0.58)
    ax2.tick_params(axis="x", labelsize=6.8)
    ax2.set_yscale("log")
    ax2.set_ylim(0.02, 120)
    ax2.set_ylabel("Transition Latency, s")
    ax2.set_xlabel("(b) Model Context Switch Park and Wake")
    for b, v in zip(bars2, d2["values"]):
        lbl = f"{v*1000:.0f}ms" if v < 0.5 else f"{v:.1f}s"
        ax2.text(b.get_x() + b.get_width() / 2, v * 1.18, lbl,
                 ha="center", va="bottom", fontsize=6.8, fontweight="bold")
    ax2.axvline(1.5, color="#BBBBBB", linestyle=":", linewidth=0.9)
    ax2.axvline(3.5, color="#BBBBBB", linestyle=":", linewidth=0.9)
    ax2.axvline(5.5, color="#BBBBBB", linestyle=":", linewidth=0.9)

    fig.tight_layout(pad=0.55)
    fig.savefig(OUT / "fig_rq1_cold_switch.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_rq2_multimodel_slo():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.6, 2.38), dpi=300,
                                   gridspec_kw={"width_ratios": [1.62, 0.88]})

    d1 = DATA["rq2_multimodel_slo_pct"]
    bars = draw_grouped_bars(ax1, d1["labels"], d1["values"], d1["groups"], width=0.52)
    ax1.tick_params(axis="x", labelsize=7.6)
    ax1.set_ylim(0, 126)
    ax1.set_ylabel("Request SLO Attainment, %")
    ax1.set_xlabel("(a) Multi Model SLO Attainment (models $\\geq$90%)")
    for b, v, m in zip(bars, d1["values"], d1["models_at_90pct"]):
        ax1.text(b.get_x() + b.get_width() / 2, v + 2.5, f"{v:.1f}%\n{m}",
                 ha="center", va="bottom", fontsize=7.6, fontweight="bold")
    ax1.axvline(2.5, color="#BBBBBB", linestyle=":", linewidth=0.9)
    ax1.axvline(3.5, color="#BBBBBB", linestyle=":", linewidth=0.9)

    d2 = DATA["rq2_eight_model_ttft_ms"]
    b2 = draw_grouped_bars(ax2, d2["labels"], d2["values"], d2["groups"], width=0.45)
    ax2.set_ylim(0, 3600)
    ax2.set_ylabel("Median TTFT, ms")
    ax2.set_xlabel("(b) Eight Model Median TTFT")
    for b, v in zip(b2, d2["values"]):
        ax2.text(b.get_x() + b.get_width() / 2, v + 80, f"{v:.0f}ms",
                 ha="center", va="bottom", fontsize=8.0, fontweight="bold")

    fig.tight_layout(pad=0.6)
    fig.savefig(OUT / "fig_rq2_multimodel_slo.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_rq3_ablation():
    fig, ax = plt.subplots(figsize=(3.30, 2.25), dpi=300)

    d = DATA["rq3_hardware_ablation_ms"]
    on_vals = d["enabled"]
    off_vals = d["baseline"]
    speedups = [off / on for on, off in zip(on_vals, off_vals)]

    x = np.arange(len(d["labels"]))
    w = 0.34
    col_on, h_on = STYLE["modelos"]
    col_off, h_off = STYLE["baseline_a"]
    ax.bar(x - w / 2, on_vals, width=w, color=col_on, hatch=h_on,
           edgecolor="black", linewidth=0.6, label="Kernel Mechanism")
    ax.bar(x + w / 2, off_vals, width=w, color=col_off, hatch=h_off,
           edgecolor="black", linewidth=0.6, label="4 KiB or Serialized")
    ax.set_yscale("log")
    ax.set_ylim(5, 75000)
    ax.set_xticks(x)
    ax.set_xticklabels(d["labels"], fontsize=7.8)
    ax.set_ylabel("Latency, ms")
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=2, fontsize=7.5)

    for i, sp in enumerate(speedups):
        top = max(on_vals[i], off_vals[i])
        lbl = f"{sp:.1f}x" if sp >= 10 else f"{sp:.2f}x"
        ax.text(x[i], top * 1.35, lbl, ha="center", va="bottom",
                fontsize=7.8, fontweight="bold", color="#111111")

    fig.tight_layout(pad=0.45)
    fig.savefig(OUT / "fig_rq3_ablation.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_rq4_single_model():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.8, 2.38), dpi=300,
                                   gridspec_kw={"width_ratios": [1.55, 0.95]})

    d1 = DATA["rq4_agent_decode_tpot_ms"]
    b1 = draw_grouped_bars(ax1, d1["labels"], d1["values"], d1["groups"], width=0.56)
    ax1.tick_params(axis="x", labelsize=7.1)
    ax1.set_yscale("log")
    ax1.set_ylim(1.2, 280)
    ax1.set_ylabel("Latency, ms (64t E2E / TPOT)")
    ax1.set_xlabel("(a) Short Request & Agent Decode Latency")
    for b, v in zip(b1, d1["values"]):
        ax1.text(b.get_x() + b.get_width() / 2, v * 1.16, f"{v:.2f}ms",
                 ha="center", va="bottom", fontsize=7.0, fontweight="bold")
    ax1.axvline(1.5, color="#BBBBBB", linestyle=":", linewidth=0.9)
    ax1.axvline(4.5, color="#BBBBBB", linestyle=":", linewidth=0.9)

    d2 = DATA["rq4_flash_sweep_ttft_ms"]
    b2 = draw_grouped_bars(ax2, d2["labels"], d2["values"], d2["groups"], width=0.50)
    ax2.set_yscale("log")
    ax2.set_ylim(250, 26000)
    ax2.set_ylabel("Median TTFT, ms")
    ax2.set_xlabel("(b) GLM-4.7-Flash Rate Sweep TTFT")
    for b, v in zip(b2, d2["values"]):
        ax2.text(b.get_x() + b.get_width() / 2, v * 1.16, f"{v:.0f}ms",
                 ha="center", va="bottom", fontsize=7.6, fontweight="bold")
    ax2.axvline(1.5, color="#BBBBBB", linestyle=":", linewidth=0.9)

    fig.tight_layout(pad=0.6)
    fig.savefig(OUT / "fig_rq4_single_model.pdf", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    plot_rq1_cold_switch()
    plot_rq2_multimodel_slo()
    plot_rq3_ablation()
    plot_rq4_single_model()
    print("Generated 4 PDF figures in", OUT)
