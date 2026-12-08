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
    fig, ax = plt.subplots(figsize=(COL_W, 2.38), dpi=300)
    d = DATA["rq1_context_switch_s"]
    # Explicit grouped x positions for clean visual separation across 4 groups
    xs = np.array([0.0, 0.90,  2.10, 3.00, 3.90, 4.80,  6.05, 7.05, 8.05,  9.30, 10.30, 11.30])
    w = 0.68
    for xi, v, g in zip(xs, d["values"], d["groups"]):
        col, hatch = STYLE[g]
        ax.bar(xi, v, width=w, color=col, hatch=hatch,
               edgecolor="black", linewidth=0.55)
    ax.set_xticks(xs)
    ax.set_xticklabels(d["labels"], fontsize=7.0, rotation=38, ha="right", rotation_mode="anchor")
    ax.set_xlim(-0.65, 11.95)
    ax.set_yscale("log")
    ax.set_ylim(0.022, 720)
    ax.set_ylabel("Latency (s)", fontsize=7.8)
    ax.set_xlabel("*Strata: fresh cold startup (no park/wake)",
                  fontsize=7.0, style="italic", color="#333333", labelpad=2)

    # Value labels with careful offsets so adjacent staircase labels never touch
    fmt_labels = [
        "66ms", "3.0s",
        "60ms", "602ms", "66ms", "10.3s",
        "735ms", "1.4s", "25.0s",
        "104ms", "20.2s", "31.1s",
    ]
    y_mults = [1.22, 1.22,  1.22, 1.22, 1.22, 1.22,  1.15, 1.42, 1.24,  1.22, 1.15, 1.42]
    x_nudges = [0.0, 0.0,   0.0, 0.0, 0.0, 0.0,     -0.14, 0.06, 0.0,   0.0, -0.14, 0.12]
    for xi, v, lbl, ym, xn in zip(xs, d["values"], fmt_labels, y_mults, x_nudges):
        ax.text(xi + xn, v * ym, lbl,
                ha="center", va="bottom", fontsize=7.0, fontweight="bold")

    for div_x in (1.50, 5.42, 8.68):
        ax.axvline(div_x, color="#BBBBBB", linestyle=":", linewidth=0.9)
    add_group_headers(
        ax,
        [(0.45, "0.6B\nPark"), (3.45, "27B Park\n(S2 / S1)"), (7.05, "27B\nWake"), (10.30, "Flash\nWake/Cold")],
        y_axes=0.98,
        fontsize=7.0,
    )
    handles = [
        make_patch("modelos_park", "Ours Park"),
        make_patch("modelos", "Ours Wake"),
        make_patch("modelos_cold", "Ours Cold"),
        make_patch("baseline", "Linux (*fresh cold)"),
    ]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 1.01),
              ncol=2, frameon=False, fontsize=7.0, columnspacing=0.9, handlelength=1.3, labelspacing=0.22)
    fig.tight_layout(pad=0.18)
    fig.savefig(OUT / "fig_rq1_switch.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_rq2_slo():
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(COL_W, 2.74), dpi=300,
                                   gridspec_kw={"height_ratios": [1.04, 1.0]})
    d = DATA["rq2_multimodel_slo_pct"]

    # Panel (a): Within 32 GiB VRAM (2M & 4M)
    top = d["below_wall"]
    xs1 = np.array([0.0, 1.00, 2.00,  3.35, 4.35, 5.35, 6.35, 7.35])
    for xi, v, g in zip(xs1, top["values"], top["groups"]):
        col, hatch = STYLE[g]
        ax1.bar(xi, v, width=0.68, color=col, hatch=hatch, edgecolor="black", linewidth=0.55)
    ax1.set_xticks(xs1)
    ax1.set_xticklabels(
        ["Ours", "kv/MPS/TS", "Sleep2", "Ours", "MPS", "kvcached", "TS", "Sleep2"],
        fontsize=7.0, rotation=24, ha="right", rotation_mode="anchor",
    )
    ax1.set_xlim(-0.62, 8.00)
    ax1.set_ylim(0, 180)
    ax1.set_yticks([0, 50, 100])
    ax1.set_ylabel("SLO (%)", fontsize=7.4)
    ax1.set_title("(a) Fits in 32 GiB VRAM: 2M & 4M (26.5 GiB)",
                  fontsize=7.3, fontweight="bold", color="#005288", pad=2.5, loc="left")
    x_nudges1 = [0.0, 0.0, 0.0,  -0.06, 0.0, -0.06, 0.08, 0.0]
    for xi, v, m, xn in zip(xs1, top["values"], top["models_at_90pct"], x_nudges1):
        vlbl = "100%" if v >= 99.95 else f"{v:.1f}%"
        ax1.text(xi + xn, v + 3.0, f"{vlbl}\n{m}", ha="center", va="bottom",
                 fontsize=7.0, fontweight="bold", linespacing=0.92)
    ax1.axvline(2.68, color="#BBBBBB", linestyle=":", linewidth=0.9)
    add_group_headers(ax1, [(1.00, "2 Models"), (5.35, "4 Models")], y_axes=0.99, fontsize=7.0)

    # Panel (b): Beyond 32 GiB VRAM wall (6M & 8M)
    bot = d["beyond_wall"]
    xs2 = np.array([0.0, 1.05,  2.45, 3.50, 4.55, 5.65])
    ax2.set_facecolor("#FFF7F6")
    for xi, v, g, m, ftag in zip(xs2, bot["values"], bot["groups"], bot["models_at_90pct"], bot["fail_tags"]):
        col, hatch = STYLE[g]
        if v > 0:
            ax2.bar(xi, v, width=0.70, color=col, hatch=hatch, edgecolor="black", linewidth=0.55)
            ax2.text(xi, v + 3.0, f"{v:.1f}%\n{m}", ha="center", va="bottom",
                     fontsize=7.0, fontweight="bold", linespacing=0.92)
        else:
            ax2.plot(xi, 9.5, marker="x", markersize=6.5, markeredgewidth=1.8, color="#B30000", zorder=5)
            ax2.text(xi, 21.0, f"{ftag}\n{m}", ha="center", va="bottom",
                     fontsize=7.0, fontweight="bold", color="#B30000", linespacing=0.92)
    ax2.set_xticks(xs2)
    ax2.set_xticklabels(bot["labels"], fontsize=7.0)
    ax2.set_xlim(-0.72, 6.40)
    ax2.set_ylim(0, 128)
    ax2.set_yticks([0, 50, 100])
    ax2.set_ylabel("SLO (%)", fontsize=7.4)
    ax2.set_title("(b) Beyond 32 GiB Wall: 6M (37.5 GB) & 8M (39.9 GB)",
                  fontsize=7.3, fontweight="bold", color="#B30000", pad=2.5, loc="left")
    ax2.axvline(1.75, color="#BBBBBB", linestyle=":", linewidth=0.9)
    add_group_headers(ax2, [(0.525, "6 Models"), (4.05, "8 Models")], y_axes=0.97, fontsize=7.0)

    handles = [
        make_patch("modelos", "ModelOS"),
        make_patch("baseline", "Linux Baselines"),
        make_patch("baseline_fixed", "Fixed"),
    ]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 1.02),
               ncol=3, frameon=False, fontsize=7.1, columnspacing=0.9, handlelength=1.2)
    fig.tight_layout(rect=[0, 0, 1, 0.94], pad=0.16, h_pad=0.45)
    fig.savefig(OUT / "fig_rq2_slo.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_rq2_ttft_lending():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(COL_W, 2.06), dpi=300,
                                   gridspec_kw={"width_ratios": [1.14, 1.0]})

    # Left panel: 8M median TTFT on 31-req window AND full 1,267-req trace
    d1 = DATA["rq2_eight_model_ttft_ms"]
    x1 = np.arange(len(d1["windows"]))
    w1 = 0.36
    c_m, h_m = STYLE["modelos"]
    c_f, h_f = STYLE["baseline_fixed"]
    b1_m = ax1.bar(x1 - w1 / 2, d1["modelos"], width=w1, color=c_m, hatch=h_m,
                   edgecolor="black", linewidth=0.55)
    b1_f = ax1.bar(x1 + w1 / 2, d1["fixed"], width=w1, color=c_f, hatch=h_f,
                   edgecolor="black", linewidth=0.55)
    ax1.set_xticks(x1)
    ax1.set_xticklabels(d1["windows"], fontsize=7.0)
    ax1.set_ylim(0, 4700)
    ax1.set_yticks([0, 1000, 2000, 3000, 4000])
    ax1.set_yticklabels(["0", "1k", "2k", "3k", "4k"], fontsize=7.0)
    ax1.set_ylabel("Median TTFT (ms)", fontsize=7.4)
    ax1.set_xlabel("(a) 8M TTFT (4.46$\\times$ / 21.8$\\times$)", fontsize=7.1)

    for b, v in zip(b1_m, d1["modelos"]):
        ax1.text(b.get_x() + b.get_width() / 2, v + 85, f"{v:.0f}",
                 ha="center", va="bottom", fontsize=7.0, fontweight="bold", color="#005288")
    for b, v in zip(b1_f, d1["fixed"]):
        ax1.text(b.get_x() + b.get_width() / 2, v + 85, f"{v:,.0f}",
                 ha="center", va="bottom", fontsize=7.0, fontweight="bold")
    ratios = [f / m for m, f in zip(d1["modelos"], d1["fixed"])]
    for xi, r, fval in zip(x1, ratios, d1["fixed"]):
        rlbl = f"{r:.1f}$\\times$" if r >= 10 else f"{r:.2f}$\\times$"
        ax1.text(xi, fval + 620, rlbl, ha="center", va="bottom", fontsize=7.1,
                 fontweight="bold", color="#005288",
                 bbox=dict(boxstyle="round,pad=0.10", facecolor="#EEF6FC", edgecolor="#0072B2", linewidth=0.5))

    # Right panel: 6M lending completions + kvcached OOM / Sleep2 13.7% callout
    d2 = DATA["rq2_six_model_completed"]
    x2 = np.arange(len(d2["labels"]))
    for xi, v, g in zip(x2, d2["values"], d2["groups"]):
        col, hatch = STYLE[g]
        if v > 0:
            ax2.bar(xi, v, width=0.56, color=col, hatch=hatch, edgecolor="black", linewidth=0.55)
            ax2.text(xi, v + 45, f"{v:,}", ha="center", va="bottom", fontsize=7.0, fontweight="bold")
        else:
            ax2.plot(xi, 95, marker="x", markersize=6.5, markeredgewidth=1.8, color="#B30000", zorder=5)
            ax2.text(xi, 230, "OOM", ha="center", va="bottom", fontsize=7.0,
                     fontweight="bold", color="#B30000")
    ax2.set_xticks(x2)
    ax2.set_xticklabels(["Ours\n(Lend)", "Fixed\n(Base)", "kv\n(OOM)"], fontsize=7.0)
    ax2.set_ylim(0, 2120)
    ax2.set_yticks([0, 500, 1000, 1500])
    ax2.set_yticklabels(["0", "500", "1k", "1.5k"], fontsize=7.0)
    ax2.set_ylabel("Completed Req.", fontsize=7.4)
    ax2.set_xlabel("(b) 6M Lending (+15.1%)", fontsize=7.1)
    ax2.text(
        0.52, 0.97, "Sleep2: 13.7% SLO",
        transform=ax2.transAxes, ha="center", va="top", fontsize=7.0, color="#8B1A1A",
        bbox=dict(boxstyle="round,pad=0.13", facecolor="#FFF5F3", edgecolor="#D55E00", linewidth=0.55),
    )

    handles = [
        make_patch("modelos", "ModelOS (Global)"),
        make_patch("baseline_fixed", "Fixed Placement"),
    ]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 1.02),
               ncol=2, frameon=False, fontsize=7.1)
    fig.tight_layout(rect=[0, 0, 1, 0.90], pad=0.18, w_pad=0.45)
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
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(COL_W, 2.08), dpi=300,
                                   gridspec_kw={"width_ratios": [1.06, 1.06]})
    d = DATA["rq4_flash_sweep_ttft_ms"]

    # Panel (a): 0.125 req/s 1x & 2x TTFT vs Strata & llama.cpp
    xs1 = np.array([0.0, 0.90, 1.80,  3.00, 3.90])
    for xi, v, g in zip(xs1, d["values"], d["groups"]):
        col, hatch = STYLE[g]
        ax1.bar(xi, v, width=0.66, color=col, hatch=hatch, edgecolor="black", linewidth=0.55)
    ax1.set_xticks(xs1)
    ax1.set_xticklabels(["Ours", "Strata", "llama", "Ours", "Strata"],
                        fontsize=7.0, rotation=32, ha="right", rotation_mode="anchor")
    ax1.set_xlim(-0.55, 4.45)
    ax1.set_yscale("log")
    ax1.set_ylim(260, 88000)
    ax1.set_ylabel("Median TTFT (ms)", fontsize=7.4)
    ax1.set_xlabel("(a) 0.125 req/s TTFT", fontsize=7.1)
    ttft_lbls = ["655", "1.7k", "9.7k", "669", "1.2k"]
    for xi, v, lbl in zip(xs1, d["values"], ttft_lbls):
        ax1.text(xi, v * 1.24, lbl, ha="center", va="bottom", fontsize=7.0, fontweight="bold")
    ax1.axvline(2.40, color="#BBBBBB", linestyle=":", linewidth=0.9)
    add_group_headers(ax1, [(0.90, "1x"), (3.45, "2x")], y_axes=0.97, fontsize=7.0)

    # Panel (b): Verified Flash TPOT across 18-pt sweep, 4-client ShareGPT, and 5-req agent
    tp = d["tpot_panel"]
    x2 = np.array([0.0, 1.05, 2.10, 3.15])
    c_m, h_m = STYLE["modelos"]
    c_b, h_b = STYLE["baseline"]

    # Bar 0: ModelOS 18-pt sweep exact min-max range [11.61, 13.92] ms (100% SLO across 0.125-4 req/s)
    ax2.bar(x2[0], tp["sweep_18pt_min_ms"], width=0.60, color=c_m, hatch=h_m,
            edgecolor="black", linewidth=0.55)
    ax2.bar(x2[0], tp["sweep_18pt_max_ms"] - tp["sweep_18pt_min_ms"],
            bottom=tp["sweep_18pt_min_ms"], width=0.60, color="#56B4E9", hatch="..",
            edgecolor="black", linewidth=0.55)
    ax2.text(x2[0], tp["sweep_18pt_max_ms"] + 0.55, "11.6-\n13.9", ha="center", va="bottom",
             fontsize=7.0, fontweight="bold", linespacing=0.90, color="#005288")

    # Bar 1: ModelOS 4-client ShareGPT (11.70 med / 12.16 p99)
    ax2.bar(x2[1], tp["sharegpt_4cli_med_ms"], width=0.60, color=c_m, hatch=h_m,
            edgecolor="black", linewidth=0.55)
    ax2.plot(x2[1], tp["sharegpt_4cli_p99_ms"], marker="D", markersize=3.4,
             markerfacecolor="white", markeredgecolor="black", markeredgewidth=0.9, zorder=5)
    ax2.text(x2[1], tp["sharegpt_4cli_p99_ms"] + 0.70, "11.7", ha="center", va="bottom",
             fontsize=7.0, fontweight="bold")

    # Bar 2: ModelOS 5-req agent (11.97 ms)
    ax2.bar(x2[2], tp["agent_ours_ms"], width=0.60, color=c_m, hatch=h_m,
            edgecolor="black", linewidth=0.55)
    ax2.text(x2[2] - 0.04, tp["agent_ours_ms"] + 0.70, "12.0", ha="center", va="bottom",
             fontsize=7.0, fontweight="bold")

    # Bar 3: Strata 5-req agent (10.09 med / 12.02 p99, 25.48 s TTFT)
    ax2.bar(x2[3], tp["agent_strata_med_ms"], width=0.60, color=c_b, hatch=h_b,
            edgecolor="black", linewidth=0.55)
    ax2.plot(x2[3], tp["agent_strata_p99_ms"], marker="D", markersize=3.4,
             markerfacecolor="white", markeredgecolor="black", markeredgewidth=0.9, zorder=5)
    ax2.text(x2[3] + 0.08, tp["agent_strata_p99_ms"] + 0.70, "10.1*", ha="center", va="bottom",
             fontsize=7.0, fontweight="bold")

    ax2.set_xticks(x2)
    ax2.set_xticklabels(["18-pt\nOurs", "4-Cli\nOurs", "Agt.\nOurs", "Agt.\nStrata"],
                        fontsize=7.0)
    ax2.set_xlim(-0.58, 3.78)
    ax2.set_ylim(0, 26.5)
    ax2.set_yticks([0, 5, 10, 15, 20])
    ax2.set_ylabel("Decode TPOT (ms)", fontsize=7.4)
    ax2.set_xlabel("(b) TPOT (100% SLO)", fontsize=7.1)
    ax2.text(
        0.52, 0.97, "llama: 107ms | $\\diamond$p99\n*Strata TTFT: 25.5s",
        transform=ax2.transAxes, ha="center", va="top", fontsize=7.0, color="#333333",
        linespacing=1.02,
        bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="#CCCCCC", linewidth=0.5, alpha=0.92),
    )

    handles = [
        make_patch("modelos", "ModelOS"),
        make_patch("modelos_park", "18-pt Range"),
        make_patch("baseline", "Linux Engines"),
    ]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 1.02),
               ncol=3, frameon=False, fontsize=7.0, columnspacing=0.65, handlelength=1.15)
    fig.tight_layout(rect=[0, 0, 1, 0.90], pad=0.18, w_pad=0.45)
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
