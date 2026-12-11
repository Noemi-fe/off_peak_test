"""Draw the README's four charts from results/.  Run: python3 -I charts/make_charts.py

Writes charts/fig1-heatmap.svg, fig2-years.svg, fig3-price.svg and fig4-day.svg. Text is drawn as
outlines and the files carry no timestamp, so a rerun on the same results gives the same files.
"""

import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch, Rectangle  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "charts")
RESULTS = json.load(open(os.path.join(ROOT, "results", "results.json"), encoding="utf-8"))
DAYS = json.load(open(os.path.join(ROOT, "results", "daily_y3.json"), encoding="utf-8"))["days"]

DAY = "2026-06-21"  # the day in Fig. 4: midsummer, chosen for illustration only

PLATE, INK, BODY, MUTED, GRID = "#ece5d5", "#1b2628", "#384244", "#59605f", "#d6cdb9"
S1, S2, G2, G3 = "#257de0", "#f47230", "#5f6766", "#8f9692"
WINDOW = "#dcd2bd"
RAMP = ["#cce3fd", "#b6d5f8", "#9dc8f7", "#84b9f3", "#6aabf1", "#519ced", "#338ced",
        "#257de0", "#2370cd", "#1b64be", "#1757ac", "#0f4a96", "#0e3d7e"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

plt.rcParams.update({
    "font.family": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
    "font.size": 10,
    "text.color": BODY,
    "axes.labelcolor": BODY,
    "axes.edgecolor": MUTED,
    "axes.facecolor": PLATE,
    "figure.facecolor": PLATE,
    "savefig.facecolor": PLATE,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "xtick.major.size": 0,
    "ytick.major.size": 0,
    "svg.fonttype": "path",
    "svg.hashsalt": "off-peak-test",
})


def month_name(key, short=False):
    """'2026-06' -> 'June 2026', or 'Jun' when short."""
    year, month = key.split("-")
    name = MONTHS[int(month) - 1]
    return name[:3] if short else f"{name} {year}"


def bare(ax):
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, format="svg", metadata={"Date": None}, bbox_inches="tight", pad_inches=0.3)
    plt.close(fig)
    print("wrote", os.path.relpath(path, ROOT))


def window_slots(slots):
    return [i for i, s in enumerate(slots) if "00:30" <= s < "05:30"]


# ------------------------------------------------------------------ Fig. 1: when the best hours fall
def fig1():
    y3 = RESULTS["years"]["Y3"]
    slots = RESULTS["slots"]
    rows = [month_name(k) for k in y3["month_keys"]]
    win = window_slots(slots)
    cmap = LinearSegmentedColormap.from_list("ramp", RAMP)
    fig, axes = plt.subplots(2, 1, figsize=(9, 7.6))
    fig.subplots_adjust(hspace=0.42)
    for ax, kind, title in ((axes[0], "green", "Greenest"), (axes[1], "cheap", "Cheapest")):
        share = np.array([[np.nan if v is None else v for v in row] for row in y3[f"heatmap_{kind}"]["share"]])
        mesh = ax.pcolormesh(np.arange(len(slots) + 1), np.arange(len(rows) + 1), share, cmap=cmap,
                             vmin=0, vmax=1, edgecolors=PLATE, linewidth=0.9)
        ax.set_xlim(0, len(slots))
        ax.set_ylim(len(rows), 0)
        ax.set_yticks(np.arange(len(rows)) + 0.5, rows)
        ticks = list(range(0, len(slots), 4))
        ax.set_xticks(np.array(ticks) + 0.5, [slots[i] for i in ticks])
        bare(ax)
        ax.add_patch(Rectangle((win[0], 0), len(win), len(rows), fill=False, edgecolor=INK, linewidth=2,
                               clip_on=False, zorder=3))
        ax.text(win[0], -0.35, f"Off-peak, {slots[win[0]]} to {slots[win[-1] + 1]}", color=INK, fontsize=9,
                ha="left", va="bottom")
        ax.set_title(title, loc="left", color=INK, fontsize=12, fontweight="bold", pad=18)
    bar = fig.colorbar(mesh, ax=axes, orientation="horizontal", fraction=0.035, pad=0.07, aspect=40)
    bar.outline.set_visible(False)
    bar.set_ticks([0, 0.25, 0.5, 0.75, 1], labels=["0%", "25%", "50%", "75%", "100%"])
    bar.set_label("Share of days on which the half-hour was among the day’s ten greenest (top) or ten cheapest "
                  "(bottom), UK local time", color=BODY)
    save(fig, "fig1-heatmap.svg")


# ------------------------------------------------------------------ Fig. 2: the three years
def fig2():
    fig, ax = plt.subplots(figsize=(9, 4.4))
    x = np.arange(12)
    for v in (0, 25, 50, 75, 100):
        ax.axhline(v, color=MUTED if v in (0, 50) else GRID, linewidth=1, zorder=1,
                   linestyle=(0, (3, 3)) if v == 50 else "-")
    handles = []
    for yid, color, width, z in (("Y3", S1, 2.6, 4), ("Y2", G2, 1.8, 3), ("Y1", G3, 1.8, 2)):
        year = RESULTS["years"][yid]
        share = [m["mean_overlap_green"] * 100 for m in year["months"]]
        label = f"{month_name(year['from'][:7])} to {month_name(year['to'][:7])}"
        line, = ax.plot(x, share, color=color, linewidth=width, marker="o", markersize=4.5, zorder=z,
                        label=label, solid_capstyle="round", markeredgecolor=PLATE, markeredgewidth=0.8)
        handles.append(line)
    ax.set_xticks(x, [month_name(k, short=True) for k in RESULTS["years"]["Y3"]["month_keys"]])
    ax.set_yticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
    ax.set_ylim(-3, 103)
    ax.set_xlim(-0.4, 11.4)
    bare(ax)
    ax.set_ylabel("Share of the day’s ten greenest inside off-peak")
    ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0, 1.02), ncol=3, frameon=False,
              handlelength=1.6, columnspacing=1.6, fontsize=9)
    save(fig, "fig2-years.svg")


# ------------------------------------------------------------------ Fig. 3: greenest against cheapest
def fig3():
    months = RESULTS["years"]["Y3"]["months"]
    green = [m["carbon_saving"] for m in months]
    cheap = [m["mean_ci_W"] - m["mean_ci_C"] for m in months]
    fig, ax = plt.subplots(figsize=(9, 4.4))
    x = np.arange(12)
    for v in range(-20, 81, 20):
        ax.axhline(v, color=GRID, linewidth=1, zorder=1)
    w = 0.36
    ax.bar(x - w / 2 - 0.02, green, width=w, color=S1, zorder=3, label="Five greenest hours")
    ax.bar(x + w / 2 + 0.02, cheap, width=w, color=S2, zorder=3, label="Five cheapest hours")
    ax.axhline(0, color=INK, linewidth=1, zorder=4)
    ax.set_xticks(x, [month_name(m["month"], short=True) for m in months])
    ax.set_yticks(range(-20, 81, 20))
    ax.set_ylim(-12, 72)
    ax.set_xlim(-0.6, 11.6)
    bare(ax)
    ax.set_ylabel("gCO₂/kWh below the off-peak window")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.02), ncol=2, frameon=False, handlelength=1.2, fontsize=9)
    save(fig, "fig3-price.svg")


# ------------------------------------------------------------------ Fig. 4: one day
def day_line(day):
    """The sentence under Fig. 4, as the page's day explorer writes it."""
    import datetime as dt
    d = dt.date.fromisoformat(day["date"])
    n_green = sum(1 for w, g in zip(day["w"], day["g"]) if w and g)
    n_cheap = sum(1 for w, c in zip(day["w"], day["c"]) if w and c)
    return (f"{WEEKDAYS[d.weekday()]} {d.day} {MONTHS[d.month - 1]} {d.year}: {n_green} of the ten greenest and "
            f"{n_cheap} of the ten cheapest half-hours fell in the off-peak window.")


def fig4():
    day = next(d for d in DAYS if d["date"] == DAY)
    n = len(day["t"])
    x = np.arange(n)
    fig, axes = plt.subplots(2, 1, figsize=(9, 5.8), sharex=True)
    fig.subplots_adjust(hspace=0.32)
    panels = ((axes[0], "ci", "g", S1, "Carbon intensity, gCO₂/kWh"), (axes[1], "p", "c", S2, "Wholesale price, £/MWh"))
    for ax, key, flag, color, title in panels:
        values = np.array([np.nan if v is None else v for v in day[key]], dtype=float)
        start = None
        for i in range(n + 1):
            inside = i < n and day["w"][i]
            if inside and start is None:
                start = i
            elif not inside and start is not None:
                ax.axvspan(start - 0.5, i - 0.5, color=WINDOW, zorder=0, linewidth=0)
                start = None
        ax.plot(x, values, color=INK, linewidth=1.6, zorder=2)
        picks = [i for i in range(n) if day[flag][i]]
        ax.scatter(picks, values[picks], s=34, color=color, zorder=3, edgecolors=PLATE, linewidths=1)
        ax.grid(axis="y", color=GRID, linewidth=1)
        ax.set_axisbelow(True)
        bare(ax)
        ax.set_title(title, loc="left", color=INK, fontsize=11, fontweight="bold")
        ax.set_xlim(-0.6, n - 0.4)
    ticks = list(range(0, n, 4))
    axes[1].set_xticks(ticks, [day["t"][i] for i in ticks])
    legend = [Patch(color=WINDOW, label="off-peak window"),
              Line2D([], [], marker="o", linestyle="", color=S1, markersize=6, label="ten greenest half-hours"),
              Line2D([], [], marker="o", linestyle="", color=S2, markersize=6, label="ten cheapest half-hours")]
    axes[0].legend(handles=legend, loc="lower right", bbox_to_anchor=(1, 1.08), ncol=3, frameon=False, fontsize=9,
                   handlelength=1.2)
    save(fig, "fig4-day.svg")
    print(day_line(day))


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    fig4()
