#!/usr/bin/env python3
"""Render single-column vector PDF plots for the paper from data/results.json.

Every figure is sized strictly to USENIX single-column width (3.33 in) so no
figure spans two columns, eliminating float drift while keeping all text >= 7.0 pt.
"""

import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data" / "results.json").read_text(encoding="utf-8"))
OUT = ROOT / "figures"
OUT.mkdir(parents=True, exist_ok=True)

COL_W = 3.33

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 8.0,
    "axes.titlesize": 8.2,
    "axes.labelsize": 8.0,
    "xtick.labelsize": 7.0,
    "ytick.labelsize": 7.5,
    "legend.fontsize": 7.2,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})

STYLE = {
    "modelos":        ("#0072B2", ""),
    "modelos_park":   ("#56B4E9", ".."),
    "baseline":       ("#D55E00", "//"),
    "baseline_same":  ("#009E73", "xx"),
    "baseline_fixed": ("#7F7F7F", "--"),
}


def make_patch(style_key, label):
    col, hatch = STYLE[style_key]
    return Patch(facecolor=col, hatch=hatch, edgecolor="black", linewidth=0.6, label=label)


def draw_bars(ax, labels, values, groups, width=0.58):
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


def add_group_headers(ax, spans, y_axes=0.97, fontsize=7.1):
    for x_mid, text in spans:
        ax.text(x_mid, y_axes, text,
                transform=ax.get_xaxis_transform(),
                ha="center", va="top", fontsize=fontsize,
                fontweight="bold", color="#222222",
                bbox=dict(boxstyle="round,pad=0.12", facecolor="white",
                          edgecolor="none", alpha=0.85))


def plot_rq1_cold():
    fig, ax = plt.subplots(figsize=(COL_W, 2.08), dpi=300)
    d = DATA["rq1_cold_start_s"]
    bars = draw_bars(ax, d["labels"], d["values"], d["groups"], width=0.58)
    ax.tick_params(axis="x", labelsize=7.0)
    ax.set_yscale("log")
    ax.set_ylim(3, 5500)
    ax.set_ylabel("Cold Start (s)")
    for b, v in zip(bars, d["values"]):
        lbl = f"{v:.0f}" if v >= 100 else (f"{v:.1f}" if v >= 10 else f"{v:.1f}")
        ax.text(b.get_x() + b.get_width() / 2, v * 1.18, lbl,
                ha="center", va="bottom", fontsize=7.0, fontweight="bold")
    ax.axvline(3.5, color="#BBBBBB", linestyle=":", linewidth=0.9)
    ax.axvline(6.5, color="#BBBBBB", linestyle=":", linewidth=0.9)
    add_group_headers(ax, [(1.5, "0.6B"), (5.0, "27B"), (7.5, "Flash")])
    handles = [make_patch("modelos", "ModelOS"), make_patch("baseline", "Linux Baselines")]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 1.01),
              ncol=2, frameon=False, fontsize=7.3)
    fig.tight_layout(pad=0.22)
    fig.savefig(OUT / "fig_rq1_cold.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_rq1_switch():
    fig, ax = plt.subplots(figsize=(COL_W, 2.12), dpi=300)
    d = DATA["rq1_context_switch_s"]
    bars = draw_bars(ax, d["labels"], d["values"], d["groups"], width=0.56)
    ax.tick_params(axis="x", labelsize=7.0)
    ax.set_yscale("log")
    ax.set_ylim(0.025, 420)
    ax.set_ylabel("Transition Latency (s)")
    for b, v in zip(bars, d["values"]):
        lbl = f"{v*1000:.0f}ms" if v < 1.0 else f"{v:.1f}s"
        ax.text(b.get_x() + b.get_width() / 2, v * 1.18, lbl,
                ha="center", va="bottom", fontsize=7.0, fontweight="bold")
    ax.axvline(1.5, color="#BBBBBB", linestyle=":", linewidth=0.9)
    ax.axvline(3.5, color="#BBBBBB", linestyle=":", linewidth=0.9)
    ax.axvline(5.5, color="#BBBBBB", linestyle=":", linewidth=0.9)
    add_group_headers(ax, [(0.5, "0.6B\nPark"), (2.5, "27B\nPark"), (4.5, "27B\nWake"), (6.5, "Flash\nWake")], fontsize=7.0)
    handles = [
        make_patch("modelos_park", "Ours Park"),
        make_patch("modelos", "Ours Wake"),
        make_patch("baseline", "Linux (*cold)"),
    ]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 1.01),
              ncol=3, frameon=False, fontsize=7.0, columnspacing=0.9, handlelength=1.4)
    fig.tight_layout(pad=0.22)
    fig.savefig(OUT / "fig_rq1_switch.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_rq2_slo():
    fig, ax = plt.subplots(figsize=(COL_W, 2.08), dpi=300)
    d = DATA["rq2_multimodel_slo_pct"]
    bars = draw_bars(ax, d["labels"], d["values"], d["groups"], width=0.54)
    ax.tick_params(axis="x", labelsize=7.1)
    ax.set_ylim(0, 146)
    ax.set_yticks([0, 20, 40, 60, 80, 100])
    ax.set_ylabel("SLO Attainment (%)")
    for b, v, m in zip(bars, d["values"], d["models_at_90pct"]):
        ax.text(b.get_x() + b.get_width() / 2, v + 2.5, f"{v:.1f}%\n{m}",
                ha="center", va="bottom", fontsize=7.0, fontweight="bold")
    ax.axvline(2.5, color="#BBBBBB", linestyle=":", linewidth=0.9)
    ax.axvline(3.5, color="#BBBBBB", linestyle=":", linewidth=0.9)
    add_group_headers(ax, [(1.0, "2 Models"), (3.0, "4M"), (4.5, "8 Models")])
    handles = [
        make_patch("modelos", "ModelOS"),
        make_patch("baseline", "Linux"),
        make_patch("baseline_fixed", "Fixed"),
    ]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 1.01),
              ncol=3, frameon=False, fontsize=7.2, columnspacing=1.0)
    fig.tight_layout(pad=0.22)
    fig.savefig(OUT / "fig_rq2_slo.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_rq2_ttft_lending():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(COL_W, 1.88), dpi=300)
    d1 = DATA["rq2_eight_model_ttft_ms"]
    b1 = draw_bars(ax1, d1["labels"], d1["values"], d1["groups"], width=0.50)
    ax1.set_ylim(0, 3900)
    ax1.set_ylabel("Median TTFT (ms)")
    ax1.set_xlabel("(a) 8M TTFT (4.46$\\times$)", fontsize=7.5)
    for b, v in zip(b1, d1["values"]):
        ax1.text(b.get_x() + b.get_width() / 2, v + 95, f"{v:.0f}ms",
                 ha="center", va="bottom", fontsize=7.1, fontweight="bold")

    d2 = DATA["rq2_six_model_completed"]
    b2 = draw_bars(ax2, d2["labels"], d2["values"], d2["groups"], width=0.50)
    ax2.set_ylim(0, 1780)
    ax2.set_ylabel("Completed Req.")
    ax2.set_xlabel("(b) 6M Lending (+15.1%)", fontsize=7.5)
    for b, v in zip(b2, d2["values"]):
        ax2.text(b.get_x() + b.get_width() / 2, v + 45, f"{v:,}",
                 ha="center", va="bottom", fontsize=7.1, fontweight="bold")

    handles = [
        make_patch("modelos", "ModelOS (Global)"),
        make_patch("baseline_fixed", "Fixed Placement"),
    ]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 1.02),
               ncol=2, frameon=False, fontsize=7.2)
    fig.tight_layout(rect=[0, 0, 1, 0.89], pad=0.22, w_pad=0.55)
    fig.savefig(OUT / "fig_rq2_ttft_lending.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_rq3_ablation():
    fig, ax = plt.subplots(figsize=(COL_W, 2.08), dpi=300)
    d = DATA["rq3_hardware_ablation_ms"]
    on_vals = d["enabled"]
    off_vals = d["baseline"]
    speedups = [off / on for on, off in zip(on_vals, off_vals)]

    x = np.arange(len(d["labels"]))
    w = 0.36
    col_on, h_on = STYLE["modelos"]
    col_off, h_off = STYLE["baseline"]
    ax.bar(x - w / 2, on_vals, width=w, color=col_on, hatch=h_on,
           edgecolor="black", linewidth=0.6, label="Kernel Mechanism On")
    ax.bar(x + w / 2, off_vals, width=w, color=col_off, hatch=h_off,
           edgecolor="black", linewidth=0.6, label="Mechanism Off (Baseline)")
    ax.set_yscale("log")
    ax.set_ylim(5, 95000)
    ax.set_xticks(x)
    ax.set_xticklabels(d["labels"], fontsize=7.3)
    ax.set_ylabel("Latency (ms)")
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=2, fontsize=7.0)

    for i, sp in enumerate(speedups):
        top = max(on_vals[i], off_vals[i])
        lbl = f"{sp:.1f}\u00d7" if sp >= 10 else f"{sp:.2f}\u00d7"
        ax.text(x[i], top * 1.38, lbl, ha="center", va="bottom",
                fontsize=7.4, fontweight="bold", color="#111111")

    fig.tight_layout(pad=0.22)
    fig.savefig(OUT / "fig_rq3_ablation.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_rq4_tpot():
    fig, ax = plt.subplots(figsize=(COL_W, 2.15), dpi=300)
    d = DATA["rq4_agent_decode_tpot_ms"]
    bars = draw_bars(ax, d["labels"], d["values"], d["groups"], width=0.56)
    ax.tick_params(axis="x", labelsize=7.0)
    ax.set_yscale("log")
    ax.set_ylim(1.2, 680)
    ax.set_ylabel("Latency (ms)")
    for b, v in zip(bars, d["values"]):
        lbl = f"{v:.0f}" if v >= 100 else f"{v:.1f}"
        ax.text(b.get_x() + b.get_width() / 2, v * 1.18, lbl,
                ha="center", va="bottom", fontsize=7.0, fontweight="bold")
    ax.axvline(1.5, color="#BBBBBB", linestyle=":", linewidth=0.9)
    ax.axvline(4.5, color="#BBBBBB", linestyle=":", linewidth=0.9)
    add_group_headers(ax, [(0.5, "0.6B E2E"), (3.0, "27B TPOT"), (5.5, "Flash TPOT")], fontsize=7.0)
    handles = [
        make_patch("modelos", "ModelOS"),
        make_patch("baseline_same", "Same Img Linux"),
        make_patch("baseline", "Linux Engines"),
    ]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 1.01),
              ncol=3, frameon=False, fontsize=7.0, columnspacing=0.6, handlelength=1.2)
    fig.tight_layout(pad=0.22)
    fig.savefig(OUT / "fig_rq4_tpot.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_rq4_flash_sweep():
    fig, ax = plt.subplots(figsize=(COL_W, 1.98), dpi=300)
    d = DATA["rq4_flash_sweep_ttft_ms"]
    bars = draw_bars(ax, d["labels"], d["values"], d["groups"], width=0.52)
    ax.tick_params(axis="x", labelsize=7.2)
    ax.set_yscale("log")
    ax.set_ylim(250, 68000)
    ax.set_ylabel("Median TTFT (ms)")
    for b, v in zip(bars, d["values"]):
        ax.text(b.get_x() + b.get_width() / 2, v * 1.18, f"{v:.0f}ms",
                ha="center", va="bottom", fontsize=7.0, fontweight="bold")
    ax.axvline(2.5, color="#BBBBBB", linestyle=":", linewidth=0.9)
    add_group_headers(ax, [(1.0, "1x Output Length"), (3.5, "2x Length")], fontsize=7.1)
    handles = [make_patch("modelos", "ModelOS"), make_patch("baseline", "Linux Engines")]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 1.01),
              ncol=2, frameon=False, fontsize=7.3)
    fig.tight_layout(pad=0.22)
    fig.savefig(OUT / "fig_rq4_flash_sweep.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_rq4_footprint():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(COL_W, 1.95), dpi=300,
                                   gridspec_kw={"width_ratios": [0.95, 1.15]})
    fp = DATA["rq4_footprint"]

    d1 = fp["max_context_k"]
    b1 = draw_bars(ax1, d1["labels"], d1["values"], d1["groups"], width=0.52)
    ax1.set_ylim(0, 63)
    ax1.set_ylabel("Max 27B Context (K)")
    ax1.set_xlabel("(a) Context (+2.6 GiB)", fontsize=7.4)
    for b, v in zip(b1, d1["values"]):
        ax1.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.1f}K",
                 ha="center", va="bottom", fontsize=7.0, fontweight="bold")

    d2 = fp["kernel_mib"]
    b2 = draw_bars(ax2, d2["labels"], d2["values"], d2["groups"], width=0.54)
    ax2.set_ylim(0, 27.5)
    ax2.set_ylabel("Kernel Text (MiB)")
    ax2.set_xlabel("(b) OS Footprint (0 IRQ)", fontsize=7.4)
    for b, v in zip(b2, d2["values"]):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.7, f"{v:.1f}",
                 ha="center", va="bottom", fontsize=7.0, fontweight="bold")

    handles = [
        make_patch("modelos", "ModelOS"),
        make_patch("baseline_same", "Linux Core"),
        make_patch("baseline", "Linux Stack"),
    ]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 1.02),
               ncol=3, frameon=False, fontsize=7.0, columnspacing=0.7, handlelength=1.2)
    fig.tight_layout(rect=[0, 0, 1, 0.89], pad=0.22, w_pad=0.55)
    fig.savefig(OUT / "fig_rq4_footprint.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_motivation():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(COL_W, 1.85),
                                   gridspec_kw={"width_ratios": [1.18, 1.0]})

    # (a) M4: Linux UVM fault migration vs Explicit Pinned DMA vs Resident VRAM
    u = DATA["motivation_uvm_ms"]
    x = np.arange(len(u["sizes"]))
    w = 0.27
    c_uvm, h_uvm = STYLE["baseline"]
    c_dma, h_dma = STYLE["modelos"]
    c_res, h_res = STYLE["baseline_same"]
    ax1.bar(x - w, u["uvm_fault"], width=w, color=c_uvm, hatch=h_uvm,
            edgecolor="black", linewidth=0.55, zorder=3)
    ax1.bar(x, u["pinned_dma"], width=w, color=c_dma, hatch=h_dma,
            edgecolor="black", linewidth=0.55, zorder=3)
    ax1.bar(x + w, u["resident"], width=w, color=c_res, hatch=h_res,
            edgecolor="black", linewidth=0.55, zorder=3)
    ax1.set_yscale("log")
    ax1.set_ylim(0.15, 4500)
    ax1.set_ylabel("Latency (ms)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(u["sizes"], fontsize=7.0)
    ax1.set_xlabel("(a) Blind UVM vs. DMA", fontsize=7.5, labelpad=2)
    ax1.set_axisbelow(True)
    for idx, (uv, dm) in enumerate(zip(u["uvm_fault"], u["pinned_dma"])):
        ratio = uv / dm
        ax1.text(x[idx] - w * 0.25, uv * 1.18, f"{ratio:.1f}x", ha="center",
                 va="bottom", fontsize=7.0, fontweight="bold", color="#992200")

    # (b) M2 & M3: Idle VRAM & Agent KV waste
    wdata = DATA["motivation_waste_pct"]
    x2 = np.arange(len(wdata["labels"]))
    bar_keys = ["baseline", "baseline_fixed", "baseline"]
    for xi, val, key in zip(x2, wdata["values"], bar_keys):
        col, ht = STYLE[key]
        ax2.bar(xi, val, width=0.56, color=col, hatch=ht,
                edgecolor="black", linewidth=0.55, zorder=3)
        ax2.text(xi, val + 2.2, f"{val:.1f}%", ha="center", va="bottom",
                 fontsize=7.0, fontweight="bold")
    ax2.set_ylim(0, 118)
    ax2.set_yticks([0, 25, 50, 75, 100])
    ax2.set_ylabel("Share (%)")
    ax2.set_xticks(x2)
    ax2.set_xticklabels(wdata["labels"], fontsize=7.0)
    ax2.set_xlabel("(b) Static VRAM & KV Waste", fontsize=7.5, labelpad=2)
    ax2.set_axisbelow(True)

    handles = [
        make_patch("baseline", "UVM / Idle Waste"),
        make_patch("modelos", "Pinned DMA"),
        make_patch("baseline_same", "Resident"),
    ]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 1.03),
               ncol=3, frameon=False, fontsize=7.0, columnspacing=0.65, handlelength=1.15)
    fig.tight_layout(rect=[0, 0, 1, 0.89], pad=0.20, w_pad=0.55)
    fig.savefig(OUT / "fig_motivation.pdf", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    plot_motivation()
    plot_rq1_cold()
    plot_rq1_switch()
    plot_rq2_slo()
    plot_rq2_ttft_lending()
    plot_rq3_ablation()
    plot_rq4_tpot()
    plot_rq4_flash_sweep()
    plot_rq4_footprint()
    print("Generated 9 single-column PDF figures in", OUT)
