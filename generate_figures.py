"""Build the README figures from toyota.csv.

Usage: python generate_figures.py [path/to/toyota.csv] [output_dir]
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch
from scipy.stats import gaussian_kde

YEAR_FILTER = 2013
MIN_MPG = 10
PETROL_PRICE_PER_LITER = 1.45
LITERS_PER_GALLON = 4.546
ANNUAL_MILEAGE = 12000
SHARED_MODELS = ["Yaris", "Corolla", "C-HR", "Auris", "RAV4"]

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


def breakeven(df, out):
    hybrid, petrol = df[df.fuelType == "Hybrid"], df[df.fuelType == "Petrol"]
    rows = [("All models", *breakeven_miles(hybrid, petrol))]
    for model in SHARED_MODELS:
        rows.append((model, *breakeven_miles(hybrid[hybrid.model == model],
                                               petrol[petrol.model == model])))
    rows = pd.DataFrame(rows, columns=["label", "premium", "miles"])

    fig, ax = plt.subplots(figsize=(10, 4.4))
    colors = [MUTED] + [FUEL_COLORS["Hybrid"]] * len(SHARED_MODELS)
    ax.barh(range(len(rows)), rows.miles, height=0.55, color=colors)
    for i, r in rows.iterrows():
        ax.text(r.miles + 3000, i,
                f"{r.miles:,.0f} mi, {r.miles / ANNUAL_MILEAGE:.1f} yr, £{r.premium:,.0f} premium",
                va="center", color=INK_2, fontsize=9, zorder=4,
                bbox=dict(facecolor=SURFACE, edgecolor="none", pad=1.5))
    five_years = 5 * ANNUAL_MILEAGE
    ax.plot([five_years, five_years], [len(rows) - 0.4, -0.55], color=INK_2, linewidth=1, zorder=3)
    ax.text(five_years, -0.62, "5 years at 12,000 mi/yr", ha="center", va="bottom",
            color=INK_2, fontsize=8.5)

    ax.set_yticks(range(len(rows)), ["All models\n(fleet average)"] + SHARED_MODELS)
    ax.set_ylim(len(rows) - 0.4, -1.0)
    ax.set_xlim(0, 360000)
    ax.xaxis.set_major_formatter(lambda x, _: f"{x / 1000:.0f}k")
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("Miles until fuel and tax savings cover the hybrid price premium")
    same_model = rows.miles.iloc[1:]
    ax.set_title(f"Within the same model, a hybrid pays back in {same_model.min() / 1000:.0f}k "
                 f"to {same_model.max() / 1000:.0f}k miles", pad=28)
    subtitle(ax, f"Hybrid vs petrol of the same model, petrol at £{PETROL_PRICE_PER_LITER:.2f}/l, "
                 "manufacturer mpg, resale value ignored")
    fig.tight_layout()
    fig.savefig(out / "breakeven.png")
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


if __name__ == "__main__":
    main()
