"""Build the README figures from toyota.csv.

Usage: python generate_figures.py [path/to/toyota.csv] [output_dir]
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import MultipleLocator
from scipy.stats import gaussian_kde, linregress

YEAR_FILTER = 2013
MIN_MPG = 10
PETROL_PRICE_PER_LITER = 1.45
LITERS_PER_GALLON = 4.546
ANNUAL_MILEAGE = 12000
SHARED_MODELS = ["Yaris", "Corolla", "C-HR", "Auris", "RAV4"]
FLEET_LABEL = "All models\n(fleet average)"
FLEET_GAP = 0.7
DEPRECIATION_FUELS = ["Hybrid", "Petrol", "Diesel"]
AXIS_QUANTILE = 0.99

FUEL_ORDER = ["Hybrid", "Petrol", "Diesel", "Other"]
FUEL_COLORS = {"Hybrid": "#2a78d6", "Petrol": "#eb6834", "Diesel": "#1baf7a", "Other": "#eda100"}
SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK_2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
AXIS = "#c3c2b7"

plt.rcParams.update({
    "font.family": ["Noto Sans", "DejaVu Sans"],
    "font.size": 10,
    "figure.facecolor": SURFACE,
    "axes.facecolor": SURFACE,
    "axes.edgecolor": AXIS,
    "axes.labelcolor": INK_2,
    "axes.titlecolor": INK,
    "axes.titlesize": 12,
    "axes.titleweight": "semibold",
    "axes.titlelocation": "left",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "xtick.labelcolor": INK_2,
    "ytick.labelcolor": INK_2,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
    "legend.frameon": False,
    "savefig.dpi": 200,
    "savefig.facecolor": SURFACE,
})


def load(path):
    df = pd.read_csv(path)
    df["model"] = df["model"].str.strip()
    df = df[df.engineSize > 0]
    df = df[df.mpg >= MIN_MPG]
    return df[df.year >= YEAR_FILTER].copy()


def fuel_cost_per_mile(mpg):
    return LITERS_PER_GALLON * PETROL_PRICE_PER_LITER / mpg


def breakeven_miles(hybrid, petrol):
    premium = hybrid.price.mean() - petrol.price.mean()
    saving = (fuel_cost_per_mile(petrol.mpg.mean()) - fuel_cost_per_mile(hybrid.mpg.mean())
              + (petrol.tax.mean() - hybrid.tax.mean()) / ANNUAL_MILEAGE)
    return premium, premium / saving


def subtitle(ax, text):
    ax.text(0, 1.02, text, transform=ax.transAxes, color=INK_2, fontsize=9.5, va="bottom")


def fuel_legend(ax, fuels, **kw):
    handles = [Patch(color=FUEL_COLORS[f], label=f) for f in fuels]
    ax.legend(handles=handles, ncol=len(fuels), handlelength=1, handleheight=1,
              columnspacing=1.4, labelcolor=INK_2, **kw)


def stacked_share(ax, shares, height=0.55):
    left = np.zeros(len(shares))
    for fuel in FUEL_ORDER:
        widths = shares[fuel].to_numpy()
        ax.barh(range(len(shares)), widths, left=left, height=height,
                color=FUEL_COLORS[fuel], edgecolor=SURFACE, linewidth=2)
        left += widths


def fuel_mix_by_price(df, out):
    bands = pd.cut(df.price, [0, 10000, 15000, 20000, np.inf],
                   labels=["Up to £10k", "£10k to £15k", "£15k to £20k", "Over £20k"])
    counts = pd.crosstab(bands, df.fuelType).reindex(columns=FUEL_ORDER, fill_value=0)
    shares = counts.div(counts.sum(axis=1), axis=0) * 100

    fig, ax = plt.subplots(figsize=(10, 4.2))
    stacked_share(ax, shares)
    for i, (band, row) in enumerate(shares.iterrows()):
        ax.text(row["Hybrid"] / 2, i, f"{row['Hybrid']:.0f}%", ha="center", va="center",
                color="white", fontsize=10, fontweight="semibold")
        ax.text(101.5, i, f"n = {counts.loc[band].sum():,}", va="center", color=INK_2, fontsize=9)

    ax.set_yticks(range(len(shares)), shares.index)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    hybrid = shares["Hybrid"]
    ax.set_title(f"Hybrids are {hybrid.iloc[0]:.0f}% of listings up to £10k and "
                 f"{hybrid.iloc[-1]:.0f}% over £20k", pad=28)
    subtitle(ax, f"Fuel type share by listed price, {len(df):,} Toyotas registered 2013 to 2020")
    fuel_legend(ax, FUEL_ORDER, loc="lower right", bbox_to_anchor=(1.0, 1.0), fontsize=9)
    fig.tight_layout()
    fig.savefig(out / "fuel_mix_by_price.png")
    plt.close(fig)


def model_mix(df, out):
    counts = pd.crosstab(df.model, df.fuelType).reindex(columns=FUEL_ORDER, fill_value=0)
    counts = counts.loc[counts.sum(axis=1).nlargest(10).index]

    fig, ax = plt.subplots(figsize=(10, 5.2))
    left = np.zeros(len(counts))
    for fuel in FUEL_ORDER:
        widths = counts[fuel].to_numpy()
        ax.barh(range(len(counts)), widths, left=left, height=0.62,
                color=FUEL_COLORS[fuel], edgecolor=SURFACE, linewidth=2)
        left += widths
    for i, (model, row) in enumerate(counts.iterrows()):
        total = row.sum()
        ax.text(total + 25, i, f"{total:,}, {100 * row['Hybrid'] / total:.0f}% hybrid",
                va="center", color=INK_2, fontsize=9)

    ax.set_yticks(range(len(counts)), counts.index)
    ax.invert_yaxis()
    ax.set_xlim(0, counts.sum(axis=1).max() * 1.28)
    ax.xaxis.set_major_formatter(lambda x, _: f"{x:,.0f}")
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("Listings")
    ax.set_title("The second most listed model has no hybrid version", pad=28)
    subtitle(ax, "Top 10 models by listings, split by fuel type")
    fuel_legend(ax, FUEL_ORDER, loc="lower right", bbox_to_anchor=(1.0, 1.0), fontsize=9)
    fig.tight_layout()
    fig.savefig(out / "model_mix.png")
    plt.close(fig)


def hybrid_vs_petrol(df, out):
    panels = [("price", "Listed price (£)", (0, 40000), lambda x, _: f"£{x / 1000:.0f}k"),
              ("mpg", "Manufacturer mpg", (30, 110), lambda x, _: f"{x:.0f}")]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.9))
    for ax, (col, label, xlim, fmt) in zip(axes, panels):
        grid = np.linspace(*xlim, 400)
        peak = 0
        for fuel in ["Hybrid", "Petrol"]:
            values = df.loc[df.fuelType == fuel, col]
            density = gaussian_kde(values)(grid)
            peak = max(peak, density.max())
            ax.plot(grid, density, color=FUEL_COLORS[fuel], linewidth=2, label=fuel,
                    solid_capstyle="round")
            ax.fill_between(grid, density, color=FUEL_COLORS[fuel], alpha=0.1, linewidth=0)
        # Petrol median sits left of the hybrid one in both panels, so labels face outward.
        for fuel, ha, nudge in [("Petrol", "right", -1), ("Hybrid", "left", 1)]:
            median = df.loc[df.fuelType == fuel, col].median()
            ax.plot([median, median], [0, peak * 1.32], color=FUEL_COLORS[fuel], linewidth=1)
            text = f"£{median:,.0f}" if col == "price" else f"{median:.1f}"
            pad = nudge * (xlim[1] - xlim[0]) * 0.012
            ax.text(median + pad, peak * 1.32, f"{fuel} median\n{text}", ha=ha, va="top",
                    color=INK_2, fontsize=8.5)
        ax.set_xlim(*xlim)
        ax.set_ylim(0, peak * 1.35)
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
        ax.xaxis.set_major_formatter(fmt)
        ax.set_xlabel(label)
    axes[0].set_title("Hybrids list higher and claim better mpg", pad=28)
    subtitle(axes[0], "Distribution of listings, hybrid vs petrol")
    fuel_legend(axes[1], ["Hybrid", "Petrol"], loc="lower right", bbox_to_anchor=(1.0, 1.0), fontsize=9)
    fig.tight_layout()
    fig.savefig(out / "hybrid_vs_petrol.png")
    plt.close(fig)


def breakeven_table(df):
    hybrid, petrol = df[df.fuelType == "Hybrid"], df[df.fuelType == "Petrol"]
    groups = [(m, hybrid[hybrid.model == m], petrol[petrol.model == m]) for m in SHARED_MODELS]
    rows = []
    for label, h, p in groups + [(FLEET_LABEL, hybrid, petrol)]:
        premium, miles = breakeven_miles(h, p)
        rows.append((label, p.price.mean(), h.price.mean(), premium, miles))
    rows = pd.DataFrame(rows, columns=["label", "petrol", "hybrid", "premium", "miles"])
    rows["years"] = rows.miles / ANNUAL_MILEAGE
    # Fastest payback on top, fleet average kept last.
    models = rows.iloc[:-1].sort_values("miles")
    return pd.concat([models, rows.iloc[-1:]], ignore_index=True)


def row_positions(n):
    return np.r_[np.arange(n - 1), n - 1 + FLEET_GAP]


def two_tone(ax, x, y, lead, rest, size=10, **kw):
    lead = ax.text(x, y, lead, va="center", color=INK, fontsize=size, fontweight="semibold", **kw)
    ax.annotate(rest, xy=(1, 0.5), xycoords=lead, xytext=(5, 0), textcoords="offset points",
                va="center", color=INK_2, fontsize=size)


def thousands(prefix=""):
    return lambda x, _: f"{prefix}{x / 1000:.0f}k" if x else f"{prefix}0"


def heading(fig, ax, title, sub, top=0.97):
    x = ax.get_position().x0
    fig.text(x, top, title, fontsize=12, fontweight="semibold", color=INK, va="top")
    fig.text(x, top - 0.07, sub, fontsize=9.5, color=INK_2, va="top", linespacing=1.3)


def breakeven_title(rows):
    fastest, fleet = rows.iloc[0], rows.iloc[-1]
    return (f"A {fastest.label} hybrid pays back its premium in {fastest.years:.1f} years. "
            f"The fleet average says {fleet.years:.0f}.")


def breakeven_subtitle():
    return (f"Hybrid vs petrol of the same model, {ANNUAL_MILEAGE:,} miles a year, "
            f"petrol at £{PETROL_PRICE_PER_LITER:.2f}/l, manufacturer mpg, resale value ignored")


def style_rows(ax, rows, y, labels=True):
    ax.set_ylim(y[-1] + 0.6, -0.9)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    if labels:
        ax.set_yticks(y, rows.label)
        ax.get_yticklabels()[-1].set_color(MUTED)


def payback_bars(ax, rows, y, rest):
    colors = [FUEL_COLORS["Hybrid"]] * (len(rows) - 1) + [MUTED]
    ax.barh(y, rows.years, height=0.56, color=colors)
    pad = rows.years.max() * 0.015
    for yi, r in zip(y, rows.itertuples()):
        two_tone(ax, r.years + pad, yi, f"{r.years:.1f} years", rest(r))
    ax.set_xlim(0, rows.years.max() * 1.72)
    ax.set_xticks(np.arange(0, rows.years.max() + 1, 5))
    ax.xaxis.set_major_formatter(lambda x, _: f"{x:.0f}")
    ax.set_xlabel(f"Years at {ANNUAL_MILEAGE:,} miles a year")


def premium_dumbbells(ax, rows, y):
    for yi, r in zip(y, rows.itertuples()):
        fleet = r.label == FLEET_LABEL
        ax.plot([r.petrol, r.hybrid], [yi, yi], color=AXIS, linewidth=1.6, zorder=2)
        ax.scatter([r.petrol, r.hybrid], [yi, yi], s=60, zorder=3,
                   color=[FUEL_COLORS["Petrol"], FUEL_COLORS["Hybrid"]],
                   alpha=0.55 if fleet else 1)
        ax.text(r.hybrid + 450, yi, f"+£{r.premium:,.0f}", va="center", color=INK,
                fontsize=10, fontweight="semibold")
    handles = [Line2D([], [], marker="o", linestyle="", markersize=6.5,
                      color=FUEL_COLORS[fuel], label=fuel) for fuel in ["Petrol", "Hybrid"]]
    ax.legend(handles=handles, ncol=2, loc="lower right", bbox_to_anchor=(1.0, 1.0),
              fontsize=9, handletextpad=0.1, columnspacing=1.0, borderaxespad=0.2,
              labelcolor=INK_2)
    lo, hi = rows.petrol.min(), rows.hybrid.max()
    ax.set_xlim(lo - (hi - lo) * 0.12, hi + (hi - lo) * 0.32)
    ax.xaxis.set_major_locator(MultipleLocator(5000))
    ax.xaxis.set_major_formatter(thousands("£"))
    ax.set_xlabel("Mean listed price")


def breakeven(df, out):
    rows = breakeven_table(df)
    y = row_positions(len(rows))
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4.9), sharey=True,
                                      gridspec_kw={"width_ratios": [1, 1.15], "wspace": 0.08})
    fig.subplots_adjust(left=0.135, right=0.985, top=0.775, bottom=0.12)
    premium_dumbbells(left, rows, y)
    payback_bars(right, rows, y, lambda r: f"{r.miles:,.0f} miles")
    style_rows(left, rows, y)
    style_rows(right, rows, y, labels=False)
    left.set_title("Price premium", fontsize=10.5, pad=8)
    right.set_title("Years for fuel and tax savings to pay it back", fontsize=10.5, pad=8)
    heading(fig, left, breakeven_title(rows), breakeven_subtitle())
    fig.savefig(out / "breakeven.png")
    plt.close(fig)


def depreciation_fits(df):
    fits = {}
    for fuel in DEPRECIATION_FUELS:
        sub = df[df.fuelType == fuel]
        fit = linregress(sub.mileage, sub.price)
        fits[fuel] = dict(slope=fit.slope, intercept=fit.intercept, n=len(sub),
                          per_10k=-fit.slope * 10000,
                          share=-fit.slope * 10000 / fit.intercept * 100)
    return fits


def depreciation(df, out):
    fits = depreciation_fits(df)
    sub = df[df.fuelType.isin(DEPRECIATION_FUELS)]
    xmax = sub.mileage.quantile(AXIS_QUANTILE)
    ymax = sub.price.quantile(AXIS_QUANTILE)
    grid = np.linspace(0, xmax, 50)

    fig, axes = plt.subplots(1, 3, figsize=(10, 4.3), sharex=True, sharey=True,
                             gridspec_kw={"wspace": 0.08})
    fig.subplots_adjust(left=0.075, right=0.985, top=0.71, bottom=0.14)
    for ax, fuel in zip(axes, DEPRECIATION_FUELS):
        f, rows = fits[fuel], df[df.fuelType == fuel]
        # Fewer points get more opacity so the small diesel cloud stays visible.
        alpha = np.clip(300 / len(rows), 0.12, 0.4)
        ax.scatter(rows.mileage, rows.price, s=5, color=FUEL_COLORS[fuel], alpha=alpha,
                   linewidth=0, rasterized=True)
        ax.plot(grid, f["intercept"] + f["slope"] * grid, color=INK, linewidth=1.8)
        lines = [(f"Loses £{f['per_10k']:,.0f} per 10,000 miles", INK, "semibold"),
                 (f"{f['share']:.1f}% of its £{f['intercept']:,.0f} zero-mile price", INK_2, "normal"),
                 (f"n = {f['n']:,}", INK_2, "normal")]
        for i, (text, color, weight) in enumerate(lines):
            ax.annotate(text, xy=(0.97, 0.96), xycoords="axes fraction", xytext=(0, -13 * i),
                        textcoords="offset points", ha="right", va="top", color=color,
                        fontsize=9, fontweight=weight,
                        bbox=dict(facecolor=SURFACE, edgecolor="none", alpha=0.85, pad=1))
        ax.set_title(fuel, fontsize=10.5, color=FUEL_COLORS[fuel], pad=6)
        ax.grid(True)
        ax.set_axisbelow(True)
    axes[1].set_xlabel("Mileage")
    axes[0].set_xlim(0, xmax)
    axes[0].set_ylim(0, ymax)
    axes[0].xaxis.set_major_formatter(thousands())
    axes[0].yaxis.set_major_formatter(thousands("£"))
    axes[0].set_ylabel("Listed price")

    h, p = fits["Hybrid"], fits["Petrol"]
    heading(fig, axes[0],
            f"Hybrids lose more pounds per mile than petrol but a smaller share of their price "
            f"({h['share']:.1f}% vs {p['share']:.1f}%)",
            "Listed price against mileage with a straight-line fit per fuel type. Diesel loses "
            "most on both counts.\nLines are fit on every listing. Axes stop at the "
            f"{AXIS_QUANTILE * 100:.0f}th percentile of mileage and price.")
    fig.savefig(out / "depreciation.png")
    plt.close(fig)


def main():
    data = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("toyota.csv")
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("images")
    out.mkdir(parents=True, exist_ok=True)
    df = load(data)
    fuel_mix_by_price(df, out)
    model_mix(df, out)
    hybrid_vs_petrol(df, out)
    breakeven(df, out)
    depreciation(df, out)


if __name__ == "__main__":
    main()
