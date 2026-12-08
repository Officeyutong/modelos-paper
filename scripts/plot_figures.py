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
    "font.size": 8.5,
    "axes.titlesize": 8.6,
    "axes.labelsize": 8.5,
    "xtick.labelsize": 7.8,
    "ytick.labelsize": 8.0,
    "legend.fontsize": 7.8,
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
    "modelos_cold":   ("#005288", "\\\\"),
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


def add_group_headers(ax, spans, y_axes=0.97, fontsize=7.0):
    for x_mid, text in spans:
        ax.text(x_mid, y_axes, text,
                transform=ax.get_xaxis_transform(),
                ha="center", va="top", fontsize=fontsize,
                fontweight="bold", color="#222222",
                bbox=dict(boxstyle="round,pad=0.12", facecolor="white",
                          edgecolor="none", alpha=0.85))


def plot_rq1_cold():
    fig, ax = plt.subplots(figsize=(COL_W, 2.00), dpi=300)
    d = DATA["rq1_cold_start_s"]
    xs = np.array([0.0, 0.92, 1.84, 2.76, 3.68,  4.85, 5.77, 6.69,  7.86, 8.78, 9.70])
    w = 0.68
    for xi, v, g in zip(xs, d["values"], d["groups"]):
        col, hatch = STYLE[g]
        ax.bar(xi, v, width=w, color=col, hatch=hatch, edgecolor="black", linewidth=0.55)
    ax.set_xticks(xs)
    ax.set_xticklabels(d["labels"], fontsize=7.8, rotation=36, ha="right", rotation_mode="anchor")
    ax.set_xlim(-0.55, 10.25)
    ax.set_yscale("log")
    ax.set_ylim(3.0, 6200)
    ax.set_ylabel("Cold Start (s)", fontsize=8.4)
    ax.set_xlabel("*CRIU memfd+prealloc upper bound (n=5)",
                  fontsize=7.6, style="italic", color="#333333", labelpad=1.5)

    y_mults = [1.18, 1.18, 1.48, 1.16, 1.56,  1.18, 1.18, 1.18,  1.16, 1.52, 1.38]
    for xi, v, ym in zip(xs, d["values"], y_mults):
        lbl = f"{v:.0f}" if v >= 100 else f"{v:.1f}"
        ax.text(xi, v * ym, lbl, ha="center", va="bottom", fontsize=7.4, fontweight="bold")

    ax.axvline(4.26, color="#BBBBBB", linestyle=":", linewidth=0.9)
    ax.axvline(7.28, color="#BBBBBB", linestyle=":", linewidth=0.9)
    add_group_headers(ax, [(1.84, "0.6B"), (5.77, "27B"), (8.78, "Flash")], y_axes=0.97, fontsize=8.0)
    handles = [
        make_patch("modelos", "ModelOS"),
        make_patch("baseline_same", "CRIU* (memfd)"),
        make_patch("baseline", "Linux Baselines"),
    ]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 1.01),
              ncol=3, frameon=False, fontsize=7.6, columnspacing=0.65, handlelength=1.15)
    fig.tight_layout(pad=0.16)
    fig.savefig(OUT / "fig_rq1_cold.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_rq1_switch():
    fig, ax = plt.subplots(figsize=(COL_W, 2.15), dpi=300)
    d = DATA["rq1_context_switch_s"]
    xs = np.array([
        0.0, 0.92, 1.84, 2.76, 3.68,
        4.95, 5.87, 6.79,
        8.06, 8.98, 9.90,
        11.17, 12.09,
    ])
    w = 0.64
    for xi, v, g in zip(xs, d["values"], d["groups"]):
        col, hatch = STYLE[g]
        ax.bar(xi, v, width=w, color=col, hatch=hatch, edgecolor="black", linewidth=0.55)
    ax.set_xticks(xs)
    ax.set_xticklabels(d["labels"], fontsize=7.6, rotation=42, ha="right", rotation_mode="anchor")
    ax.set_xlim(-0.78, 12.88)
    ax.set_yscale("log")
    ax.set_ylim(0.025, 1300)
    ax.set_ylabel("Latency (s)", fontsize=8.4)
    ax.set_xlabel("Values in s (m = ms)", fontsize=7.6, style="italic", color="#333333", labelpad=1.5)

    fmt_labels = [
        "0.74", "1.5", "2.6", "11.2", "49.6",
        "60m", "0.60", "10.3",
        "0.74", "1.4", "25.0",
        "54m", "104m",
    ]
    y_mults = [
        1.18, 1.66, 1.18, 1.18, 1.18,
        1.20, 1.20, 1.20,
        1.18, 1.64, 1.20,
        1.20, 1.62,
    ]
    x_nudges = [
        0.04, 0.0, 0.0, 0.0, 0.0,
        -0.06, 0.0, 0.0,
        -0.12, 0.0, 0.0,
        -0.15, 0.16,
    ]
    for xi, v, lbl, ym, xn in zip(xs, d["values"], fmt_labels, y_mults, x_nudges):
        ax.text(xi + xn, v * ym, lbl, ha="center", va="bottom", fontsize=7.3, fontweight="bold")

    for div_x in (4.32, 7.42, 10.54):
        ax.axvline(div_x, color="#BBBBBB", linestyle=":", linewidth=0.9)
    add_group_headers(
        ax,
        [(1.84, "0.6B+Flash\nDisk Act."), (5.87, "27B\nPark"), (8.98, "27B\nWake"), (11.63, "Flash\nP / W")],
        y_axes=0.98,
        fontsize=7.6,
    )
    handles = [
        make_patch("modelos_park", "Ours Park"),
        make_patch("modelos", "Ours Wake/Act."),
        make_patch("baseline", "Linux / CRIU"),
    ]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 1.01),
              ncol=3, frameon=False, fontsize=7.6, columnspacing=0.70, handlelength=1.15)
    fig.tight_layout(pad=0.16)
    fig.savefig(OUT / "fig_rq1_switch.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_rq2_slo():
    from matplotlib.ticker import NullFormatter
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(COL_W, 2.75), dpi=300,
                                   gridspec_kw={"height_ratios": [1.12, 1.00]})
    d = DATA["rq2_multimodel_slo_pct"]

    # Panel (a): Beyond 32 GiB VRAM wall — 6M Bursty (N=300) & 6M Overload (N=1,800)
    bot = d["beyond_wall_6m"]
    xs1 = np.array([0.0,  1.80, 3.30, 4.80, 6.30])
    w = 0.45
    ax1.set_facecolor("#FFF8F7")
    for xi, vs, vi, g, m, ftag in zip(
        xs1, bot["server_slo_pct"], bot["interactive_slo_pct"],
        bot["groups"], bot["models_ok"], bot["fail_tags"]
    ):
        col, hatch = STYLE[g]
        if vs > 0:
            ax1.bar(xi - w / 2, vs, width=w, color=col, hatch=hatch, edgecolor="black", linewidth=0.55)
            ax1.bar(xi + w / 2, vi, width=w, color=col, hatch="..", edgecolor="black", linewidth=0.55, alpha=0.68)
            ax1.text(xi - w / 2 - 0.10, vs + 2.5, f"{vs:.1f}", ha="center", va="bottom",
                     fontsize=7.0, fontweight="bold")
            ax1.text(xi + w / 2 + 0.12, vi + 2.5, f"{vi:.1f}", ha="center", va="bottom",
                     fontsize=7.0, color="#333333")
            ax1.text(xi, max(vs, vi) + 21.0, m, ha="center", va="bottom",
                     fontsize=7.0, fontweight="bold", linespacing=0.92,
                     color="#005288" if "modelos" in g else "#444444")
        else:
            ax1.plot(xi, 12.0, marker="x", markersize=7.0, markeredgewidth=1.8, color="#B30000", zorder=5)
            ax1.text(xi, 28.0, f"{ftag}\n{m}", ha="center", va="bottom",
                     fontsize=7.4, fontweight="bold", color="#B30000", linespacing=0.95)
    ax1.axvline(0.90, color="#999999", linestyle=":", linewidth=1.0)
    ax1.set_xticks(xs1)
    ax1.set_xticklabels(bot["labels"], fontsize=7.5)
    ax1.set_xlim(-0.85, 7.15)
    ax1.set_ylim(0, 168)
    ax1.set_yticks([0, 50, 100])
    ax1.set_ylabel("SLO (%)", fontsize=8.2)
    ax1.set_title("(a) Beyond 32 GiB Wall: 6M Bursty & Overload (34.9 GiB)",
                  fontsize=8.0, fontweight="bold", color="#B30000", pad=2.5, loc="left")
    ax1.text(
        0.81, 0.96,
        "Solid: Srv / Dot: Int",
        transform=ax1.transAxes, ha="center", va="top", fontsize=7.1, color="#222222",
        bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="#CCCCCC", linewidth=0.55),
    )

    # Panel (b): Median TTFT (log scale) across 6M wall & 178-req bursts
    tc = d["ttft_comparison_ms"]
    xs2 = np.array([0.0, 0.94, 1.88,  3.12, 4.06,  5.30])
    for xi, v, g in zip(xs2, tc["values"], tc["groups"]):
        col, hatch = STYLE[g]
        ax2.bar(xi, v, width=0.62, color=col, hatch=hatch, edgecolor="black", linewidth=0.55)
    ax2.set_xticks(xs2)
    ax2.set_xticklabels(tc["labels"], fontsize=7.8)
    ax2.set_xlim(-0.58, 5.92)
    ax2.set_yscale("log")
    ax2.set_ylim(1.5, 3500000)
    ax2.set_yticks([2, 10, 100, 1000, 10000])
    ax2.set_yticklabels(["2", "10", "100", "1k", "10k"], fontsize=7.8)
    ax2.yaxis.set_minor_formatter(NullFormatter())
    ax2.set_ylabel("TTFT p50 (ms)", fontsize=8.2)
    ax2.set_title("(b) Completed Median TTFT: 6M Wall & 178-Req Bursts (3.9x)",
                  fontsize=8.0, fontweight="bold", color="#005288", pad=2.5, loc="left")
    lbls2 = ["71", "158", "18.5s", "3.5", "13.5", "18.0"]
    for xi, v, lbl in zip(xs2, tc["values"], lbls2):
        ax2.text(xi, v * 1.32, lbl, ha="center", va="bottom", fontsize=7.6, fontweight="bold")
    ax2.axvline(2.50, color="#BBBBBB", linestyle=":", linewidth=0.9)
    ax2.axvline(4.68, color="#BBBBBB", linestyle=":", linewidth=0.9)
    add_group_headers(ax2, [(0.94, "6M >32 GiB"), (3.59, "4x0.6B (3.9x)"), (5.30, "2M Mix")],
                      y_axes=0.98, fontsize=7.6)

    handles = [
        make_patch("modelos", "ModelOS"),
        make_patch("baseline_fixed", "Fixed"),
        make_patch("baseline", "Linux Baselines"),
    ]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 1.02),
               ncol=3, frameon=False, fontsize=7.8, columnspacing=0.85, handlelength=1.2)
    fig.tight_layout(rect=[0, 0, 1, 0.94], pad=0.16, h_pad=0.42)
    fig.savefig(OUT / "fig_rq2_slo.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_rq3_ablation():
    fig, ax = plt.subplots(figsize=(COL_W, 1.90), dpi=300)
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
    ax.set_ylim(5, 120000)
    ax.set_xticks(x)
    ax.set_xticklabels(d["labels"], fontsize=8.0)
    ax.set_ylabel("Latency (ms)", fontsize=8.4)
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=2, fontsize=7.8)

    for i, sp in enumerate(speedups):
        top = max(on_vals[i], off_vals[i])
        lbl = f"{sp:.1f}\u00d7" if sp >= 10 else f"{sp:.2f}\u00d7"
        ax.text(x[i], top * 1.42, lbl, ha="center", va="bottom",
                fontsize=8.2, fontweight="bold", color="#111111")

    fig.tight_layout(pad=0.18)
    fig.savefig(OUT / "fig_rq3_ablation.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_rq4_tpot():
    from matplotlib.ticker import NullFormatter
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(COL_W, 2.15), dpi=300,
                                   gridspec_kw={"width_ratios": [1.04, 1.12]})
    d = DATA["rq4_single_model"]

    # Panel (a): 0.6B short E2E (ms) & b=128 (s) + 27B 20K agent TPOT (ms)
    s = d["short_and_agent_ms"]
    xs1 = np.array([0.0, 0.96,  2.22, 3.18,  4.44, 5.40])
    for xi, v, g in zip(xs1, s["values"], s["groups"]):
        col, hatch = STYLE[g]
        ax1.bar(xi, v, width=0.66, color=col, hatch=hatch, edgecolor="black", linewidth=0.55)
    ax1.set_xticks(xs1)
    ax1.set_xticklabels(["Ours", "SGL", "Ours", "llama", "Ours", "SGL"],
                        fontsize=7.6, rotation=40, ha="right", rotation_mode="anchor")
    ax1.set_xlim(-0.76, 6.12)
    ax1.set_yscale("log")
    ax1.set_ylim(1.2, 420000)
    ax1.set_yticks([2, 10, 100, 1000, 10000])
    ax1.set_yticklabels(["2", "10", "100", "1k", "10k"], fontsize=7.6)
    ax1.yaxis.set_minor_formatter(NullFormatter())
    ax1.set_ylabel("Latency (ms)", fontsize=8.0)
    ax1.set_xlabel("(a) 0.6B & 27B Agent", fontsize=8.0)
    lbls1 = ["2.3", "5.5", "2.4k", "5.8k", "9.9", "18.2"]
    for xi, v, lbl in zip(xs1, s["values"], lbls1):
        ax1.text(xi, v * 1.35, lbl, ha="center", va="bottom", fontsize=7.2, fontweight="bold")
    ax1.axvline(1.59, color="#BBBBBB", linestyle=":", linewidth=0.9)
    ax1.axvline(3.81, color="#BBBBBB", linestyle=":", linewidth=0.9)
    add_group_headers(ax1, [(0.48, "64t\nE2E"), (2.70, "b128\nTotal"), (4.92, "27B\nTPOT")],
                      y_axes=0.98, fontsize=7.2)

    # Panel (b): Batch-16 Throughput (tokens/s) on 8B & 27B
    b = d["batch16_tok_s"]
    xs2 = np.array([0.0, 0.96, 1.92, 2.88,  4.12, 5.08, 6.04])
    for xi, v, g in zip(xs2, b["values"], b["groups"]):
        col, hatch = STYLE[g]
        ax2.bar(xi, v, width=0.66, color=col, hatch=hatch, edgecolor="black", linewidth=0.55)
    ax2.set_xticks(xs2)
    ax2.set_xticklabels(b["labels"], fontsize=7.6, rotation=40, ha="right", rotation_mode="anchor")
    ax2.set_xlim(-0.82, 6.72)
    ax2.set_ylim(0, 2100)
    ax2.set_yticks([0, 500, 1000, 1500])
    ax2.set_yticklabels(["0", "0.5k", "1.0k", "1.5k"], fontsize=7.6)
    ax2.set_ylabel("Throughput (tok/s)", fontsize=8.0)
    ax2.set_xlabel("(b) b=16 (*SGL MTP)", fontsize=8.0)
    lbls2 = ["1.12k", "936", "1.31k", "1.32k", "747", "143", "890"]
    y_o2  = [35, 35, 35, 240,  35, 35, 35]
    x_n2  = [0.10, 0.04, -0.06, 0.06,  0.0, 0.0, 0.0]
    for xi, v, lbl, yo, xn in zip(xs2, b["values"], lbls2, y_o2, x_n2):
        ax2.text(xi + xn, v + yo, lbl, ha="center", va="bottom", fontsize=7.2, fontweight="bold")
    ax2.axvline(3.50, color="#BBBBBB", linestyle=":", linewidth=0.9)
    add_group_headers(ax2, [(1.44, "8B"), (5.08, "27B")], y_axes=0.98, fontsize=7.6)

    handles = [
        make_patch("modelos", "ModelOS"),
        make_patch("baseline", "Linux Engines"),
    ]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 1.02),
               ncol=2, frameon=False, fontsize=7.8, columnspacing=1.0, handlelength=1.25)
    fig.tight_layout(rect=[0, 0, 1, 0.90], pad=0.16, w_pad=0.35)
    fig.savefig(OUT / "fig_rq4_tpot.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_rq4_footprint():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(COL_W, 1.85), dpi=300,
                                   gridspec_kw={"width_ratios": [0.95, 1.15]})
    fp = DATA["rq4_footprint"]

    d1 = fp["max_context_k"]
    b1 = draw_bars(ax1, d1["labels"], d1["values"], d1["groups"], width=0.52)
    ax1.set_ylim(0, 64)
    ax1.set_ylabel("Max 27B Context (K)", fontsize=8.0)
    ax1.set_xlabel("(a) Context (3.05x)", fontsize=8.0)
    ax1.tick_params(axis="x", labelsize=7.8)
    for b, v in zip(b1, d1["values"]):
        ax1.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.1f}K",
                 ha="center", va="bottom", fontsize=7.8, fontweight="bold")

    d2 = fp["kernel_mib"]
    b2 = draw_bars(ax2, d2["labels"], d2["values"], d2["groups"], width=0.54)
    ax2.set_ylim(0, 28.0)
    ax2.set_ylabel("Kernel Text (MiB)", fontsize=8.0)
    ax2.set_xlabel("(b) Text (3.75x / 4.94x)", fontsize=8.0)
    ax2.tick_params(axis="x", labelsize=7.6)
    for b, v in zip(b2, d2["values"]):
        ax2.text(b.get_x() + b.get_width() / 2, v + 0.7, f"{v:.1f}",
                 ha="center", va="bottom", fontsize=7.8, fontweight="bold")

    handles = [
        make_patch("modelos", "ModelOS (0 IRQ)"),
        make_patch("baseline_same", "Linux Core"),
        make_patch("baseline", "Linux Stack"),
    ]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 1.02),
               ncol=3, frameon=False, fontsize=7.6, columnspacing=0.6, handlelength=1.15)
    fig.tight_layout(rect=[0, 0, 1, 0.89], pad=0.18, w_pad=0.45)
    fig.savefig(OUT / "fig_rq4_footprint.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_motivation():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(COL_W, 1.85),
                                   gridspec_kw={"width_ratios": [1.18, 1.0]})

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
    ax1.set_ylim(0.15, 5500)
    ax1.set_xlim(-0.55, 2.55)
    ax1.set_ylabel("Latency (ms)", fontsize=8.2)
    ax1.set_xticks(x)
    ax1.set_xticklabels(["256M", "1G", "4G"], fontsize=7.8)
    ax1.set_xlabel("(a) Blind UVM vs. DMA", fontsize=8.0, labelpad=2)
    ax1.set_axisbelow(True)
    for idx, (uv, dm) in enumerate(zip(u["uvm_fault"], u["pinned_dma"])):
        ratio = uv / dm
        ax1.text(x[idx] - w * 0.25, uv * 1.22, f"{ratio:.1f}x", ha="center",
                 va="bottom", fontsize=7.6, fontweight="bold", color="#992200")

    wdata = DATA["motivation_waste_pct"]
    x2 = np.arange(len(wdata["labels"]))
    bar_keys = ["baseline", "baseline", "baseline"]
    for xi, val, key in zip(x2, wdata["values"], bar_keys):
        col, ht = STYLE[key]
        ax2.bar(xi, val, width=0.56, color=col, hatch=ht,
                edgecolor="black", linewidth=0.55, zorder=3)
        ax2.text(xi, val + 2.5, f"{val:.1f}%", ha="center", va="bottom",
                 fontsize=7.6, fontweight="bold")
    ax2.set_xlim(-0.68, 2.68)
    ax2.set_ylim(0, 122)
    ax2.set_yticks([0, 25, 50, 75, 100])
    ax2.set_ylabel("Share (%)", fontsize=8.2)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(["Idle\nVRAM", "Over\nCap.", "Idle\nKV"], fontsize=7.8)
    ax2.set_xlabel("(b) Static VRAM & KV Waste", fontsize=8.0, labelpad=2)
    ax2.set_axisbelow(True)

    handles = [
        make_patch("baseline", "UVM / Idle Waste"),
        make_patch("modelos", "Pinned DMA"),
        make_patch("baseline_same", "Resident"),
    ]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 1.03),
               ncol=3, frameon=False, fontsize=7.6, columnspacing=0.60, handlelength=1.15)
    fig.tight_layout(rect=[0, 0, 1, 0.89], pad=0.18, w_pad=0.50)
    fig.savefig(OUT / "fig_motivation.pdf", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    plot_motivation()
    plot_rq1_cold()
    plot_rq1_switch()
    plot_rq2_slo()
    plot_rq3_ablation()
    plot_rq4_tpot()
    plot_rq4_footprint()
    print("Generated 7 single-column PDF figures in", OUT)
