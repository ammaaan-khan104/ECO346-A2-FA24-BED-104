"""
ECO346 Data Visualization Techniques for Economists - Assignment 2 (Fall 2026)
Registration no.: FA24-BED-104   Section: A
Focus country: Finland (FIN). Others: India, Botswana, Tunisia, Mongolia, Pakistan

Run from the repository root:  python code/assignment2.py
It reads the data from the course repository and writes SVG files to figures/.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import FuncFormatter, NullFormatter
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import leaves_list, linkage
from scipy.spatial.distance import squareform
from statsmodels.tsa.filters.hp_filter import hpfilter

# ---------------------------------------------------------------- settings
BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
OUT = Path(__file__).resolve().parents[1] / "figures"
OUT.mkdir(exist_ok=True)

FOCUS = "FIN"
COUNTRIES = ["FIN", "IND", "BWA", "TUN", "MNG", "PAK"]
BASE_YEAR = 1990          # base year for Figure 3c

COLOR = {"FIN": "#257de0", "IND": "#f47230", "BWA": "#00b894",
         "TUN": "#f2a600", "MNG": "#ee7fac", "PAK": "#008a17"}
INK, MUTED, GRID, GREY = "#191919", "#666666", "#e6e6e6", "#c4c4c4"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
    "axes.labelcolor": MUTED, "axes.edgecolor": "#b0b0b0",
    "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "xtick.major.pad": 8, "ytick.major.pad": 6,
    "svg.hashsalt": "eco346", "figure.facecolor": "white",
})
WDI_NOTE = "Source: World Development Indicators (course file wdi_multi.csv), latest value 2019-2024."
MPD_NOTE = "Source: Maddison Project Database 2023 (course file mpd2023.csv). GDP per capita in 2011 international dollars."


def finish(fig, name, title, subtitle, note):
    """Add title, subtitle and source note (positions in inches), then save as SVG."""
    h = fig.get_figheight()
    fig.text(0.02, 1 - 0.14 / h, title, fontsize=13.5, weight="bold", va="top")
    fig.text(0.02, 1 - 0.44 / h, subtitle, fontsize=10, color=MUTED, va="top")
    fig.text(0.02, 0.10 / h, note, fontsize=8, color=MUTED, va="bottom")
    fig.savefig(OUT / f"{name}.svg", metadata={"Date": None})
    plt.close(fig)


def spread(values, gap):
    """Move label positions apart so that neighbours are at least `gap` apart."""
    order = np.argsort(values)
    pos = np.array(values, float)[order]
    for _ in range(500):
        for i in range(len(pos) - 1):
            short = gap - (pos[i + 1] - pos[i])
            if short > 1e-9:
                pos[i] -= short / 2
                pos[i + 1] += short / 2
    out = np.empty(len(pos))
    out[order] = pos
    return out


dollars = FuncFormatter(lambda v, _: f"${v:,.0f}")

# ---------------------------------------------------------------- data
wdi = pd.read_csv(BASE + "wdi_multi.csv")
names = pd.read_csv(BASE + "countries.csv").set_index("iso3")["country"]
mpd = pd.read_csv(BASE + "mpd2023.csv")

INDICATORS = ["gdppc_ppp", "life_exp", "u5mr", "ter_gross",
              "internet", "lfp_female", "fertility", "urban"]

# Cross-section: latest non-missing value between 2019 and 2024
cross = (wdi[wdi["year"].between(2019, 2024)].sort_values("year")
         .groupby("iso3")[INDICATORS].last().dropna())
assert len(cross) == 137, f"Expected 137 countries, got {len(cross)}"

# Panel: countries with GDP per capita in all 73 years, 1950-2022
panel = (mpd[mpd["year"].between(1950, 2022)
             & ~mpd["countrycode"].isin(["RUS", "SUN", "CSK", "YUG"])]
         .pivot(index="year", columns="countrycode", values="gdppc").dropna(axis=1))
assert panel.shape == (73, 141), f"Expected (73, 141), got {panel.shape}"
log_panel = np.log(panel)

# ---------------------------------------------------------------- Question 1
def score(x, low, high):
    """Goalpost score, cut at 0 and 1. If low > high the indicator is reversed."""
    return ((x - low) / (high - low)).clip(0, 1)


scores = pd.DataFrame({
    "gdppc_ppp": score(np.log(cross["gdppc_ppp"]), np.log(100), np.log(75000)),
    "life_exp": score(cross["life_exp"], 20, 85),
    "u5mr": score(cross["u5mr"], 200, 0),
    "ter_gross": score(cross["ter_gross"], 0, 100),
    "internet": score(cross["internet"], 0, 100),
    "lfp_female": score(cross["lfp_female"], 0, 100),
})
first5 = scores.iloc[:, :5]
index = pd.DataFrame({
    "I1": first5.mean(axis=1),
    "I2": first5.prod(axis=1) ** (1 / 5),
    "I3": scores.mean(axis=1),
})
rank = index.rank(ascending=False, method="min").astype(int)

fig, ax = plt.subplots(figsize=(9, 7.6))
fig.subplots_adjust(left=0.2, right=0.8, top=0.84, bottom=0.08)
for c in COUNTRIES:
    r = rank.loc[c]
    ax.plot([0, 1, 2], r, color=COLOR[c], lw=2.2, marker="o", ms=8,
            mec="white", mew=1.5, clip_on=False, zorder=3)
    bold = "bold" if c == FOCUS else "normal"
    ax.text(-0.07, r["I1"], f"{names[c]}  {r['I1']}", ha="right", va="center", weight=bold)
    below = c == FOCUS                             # keep Finland's label clear of the header
    ax.text(1, r["I2"] + (2.2 if below else -2.2), r["I2"], ha="center",
            va="top" if below else "bottom", fontsize=9, color=MUTED)
    ax.text(2.07, r["I3"], f"{r['I3']}  {names[c]}", ha="left", va="center", weight=bold)
for x in range(3):
    ax.axvline(x, color=GRID, lw=1, zorder=0)
ax.set(xlim=(0, 2), ylim=(137, 1), yticks=[])
ax.set_xticks([0, 1, 2], ["I1\narithmetic mean,\n5 indicators", "I2\ngeometric mean,\nsame 5 indicators",
                          "I3\narithmetic mean, 5 +\nwomen's participation"], color=INK)
ax.xaxis.tick_top()
ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
finish(fig, "fig1_slopegraph_ranks",
       "Adding one indicator moves the ranks more than changing the formula",
       "World rank among 137 countries (1 = highest, at the top)", WDI_NOTE)

# ---------------------------------------------------------------- Question 2
LABEL = {"gdppc_ppp": "GDP per capita (log)", "life_exp": "Life expectancy",
         "u5mr": "Under-5 mortality", "ter_gross": "Tertiary enrollment",
         "internet": "Internet use", "lfp_female": "Women's participation",
         "fertility": "Fertility", "urban": "Urban share"}
corr = (cross.assign(gdppc_ppp=np.log(cross["gdppc_ppp"]))[INDICATORS]
        .corr(method="spearman"))
mean_abs = corr.abs().where(~np.eye(8, dtype=bool)).mean().sort_values()

# Reorder by hierarchical clustering: distance = 1 - rho
dist = squareform((1 - corr).to_numpy(), checks=False)
order = corr.index[leaves_list(linkage(dist, "average", optimal_ordering=True))]
if list(order).index("gdppc_ppp") > list(order).index("u5mr"):
    order = order[::-1]
C = corr.loc[order, order]

diverging = LinearSegmentedColormap.from_list("div", ["#c43333", "#f0f0f0", "#1f66b8"])
fig, ax = plt.subplots(figsize=(8.6, 7.6))
fig.subplots_adjust(left=0.22, right=0.98, top=0.9, bottom=0.2)
im = ax.imshow(C, cmap=diverging, vmin=-1, vmax=1)
for i in range(8):
    for j in range(8):
        v = C.iat[i, j]
        ax.text(j, i, f"{v:.2f}".replace("-0.00", "0.00"), ha="center", va="center", fontsize=9,
                color="white" if abs(v) > 0.6 else INK)
ax.set_xticks(range(8), [LABEL[k] for k in order], rotation=35, ha="right", color=INK)
ax.set_yticks(range(8), [LABEL[k] for k in order], color=INK)
ax.set_xticks(np.arange(-0.5, 8), minor=True)
ax.set_yticks(np.arange(-0.5, 8), minor=True)
ax.grid(which="minor", color="white", lw=2)
ax.tick_params(which="both", length=0)
for s in ax.spines.values():
    s.set_visible(False)
cb = fig.colorbar(im, ax=ax, shrink=0.7, pad=0.03, ticks=[-1, -0.5, 0, 0.5, 1])
cb.outline.set_visible(False)
cb.set_label("Spearman correlation")
finish(fig, "fig2a_heatmap_spearman",
       "Seven indicators move together; women's participation stands apart",
       "Spearman rank correlations across 137 countries, ordered by hierarchical clustering", WDI_NOTE)

SHORT = {"gdppc_ppp": "GDP pc\n(log)", "life_exp": "Life\nexp.", "u5mr": "U5 mort.\n(rev.)",
         "ter_gross": "Tertiary", "internet": "Internet", "lfp_female": "Women's\nLFP"}
cols = list(scores.columns)
median = scores.median()
fig, axes = plt.subplots(2, 3, figsize=(11.5, 7.2), sharey=True)
fig.subplots_adjust(left=0.06, right=0.985, top=0.83, bottom=0.12, hspace=0.45, wspace=0.08)
for ax, c in zip(axes.flat, COUNTRIES):
    for other in COUNTRIES:
        if other != c:
            ax.plot(range(6), scores.loc[other, cols], color=GREY, lw=1, zorder=1)
    ax.plot(range(6), median[cols], color=MUTED, lw=1.4, ls=(0, (4, 3)), zorder=2)
    y = scores.loc[c, cols]
    ax.plot(range(6), y, color=COLOR[c], lw=2.4, marker="o", ms=7, mec="white", mew=1.2, zorder=3)
    for k, v in enumerate(y):
        above = v >= median[cols].iloc[k]
        ax.annotate(f"{v:.2f}", (k, v), xytext=(0, 7 if above else -7), textcoords="offset points",
                    ha="center", va="bottom" if above else "top", fontsize=8.5, zorder=4,
                    bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.8))
    ax.set_title(names[c] + (" (focus)" if c == FOCUS else ""))
    ax.set_xticks(range(6), [SHORT[k] for k in cols], fontsize=8)
    ax.set(ylim=(0, 1.1), xlim=(-0.35, 5.35), yticks=[0, 0.25, 0.5, 0.75, 1])
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
for ax in axes[:, 0]:
    ax.set_ylabel("Goalpost score (0-1)")
finish(fig, "fig2b_profiles_small_multiples",
       "Women's participation does not follow the rest of the profile",
       "Color = the named country; grey = the other five; dashed = median of 137 countries", WDI_NOTE)

# ---------------------------------------------------------------- Question 3
y = panel[FOCUS]
ly = np.log(y)
ma5 = ly.rolling(5, center=True).mean()          # undefined for the first and last two years
_, hp = hpfilter(ly, lamb=100)
growth = 100 * (ly[2022] - ly[1950]) / 72
idx = 100 * y / y[BASE_YEAR]
blue = COLOR[FOCUS]

fig, axes = plt.subplots(2, 2, figsize=(11.5, 8.6))
fig.subplots_adjust(left=0.08, right=0.975, top=0.87, bottom=0.08, hspace=0.3, wspace=0.2)
(a, b), (c_, d) = axes
for ax in axes.flat:
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.set_xlim(1950, 2023)
    ax.tick_params(length=0)
a.plot(y, color=blue, lw=2)
a.set_title("(a) Level, linear axis")
a.set_ylim(0, 45000)
a.yaxis.set_major_formatter(dollars)
b.plot(y, color=blue, lw=2)
b.set_yscale("log")
b.set_ylim(5000, 50000)
b.set_yticks([5000, 10000, 20000, 40000])
b.yaxis.set_major_formatter(dollars)
b.yaxis.set_minor_formatter(NullFormatter())
b.tick_params(which="both", length=0)
b.set_title("(b) Level, log axis")
c_.plot(idx, color=blue, lw=2)
c_.axhline(100, color=MUTED, lw=1, ls=(0, (4, 3)))
c_.plot(BASE_YEAR, 100, "o", color=blue, ms=8, mec="white", mew=1.5)
c_.annotate(f"{BASE_YEAR} = 100", (BASE_YEAR, 100), xytext=(-10, 9), textcoords="offset points", ha="right")
low = idx.loc[1990:1996].idxmin()
c_.annotate(f"{low}: {idx[low]:.0f}", (low, idx[low]), xytext=(8, -16), textcoords="offset points")
c_.annotate(f"2022: {idx[2022]:.0f}", (2022, idx[2022]), xytext=(0, 8), textcoords="offset points", ha="right")
c_.set_ylim(0, 170)
c_.set_title(f"(c) Index, {BASE_YEAR} = 100")
d.plot(ly, color=GREY, lw=3, label="Log GDP per capita")
d.plot(ma5, color="#f47230", lw=1.8, label="Centered 5-year moving average")
d.plot(hp, color=blue, lw=1.8, label="HP trend (λ = 100)")
d.set_title("(d) Log level with two trends")
d.set_ylabel("Log points")
d.set_ylim(8.7, 10.8)
d.legend(frameon=False, loc="upper left", fontsize=9)
ins = d.inset_axes([0.55, 0.1, 0.43, 0.42])      # zoom on the end of the sample
ins.plot(ly.loc[2010:], color=GREY, lw=3)
ins.plot(ma5.loc[2010:], color="#f47230", lw=1.8, marker="o", ms=3)
ins.plot(hp.loc[2010:], color=blue, lw=1.8)
ins.set(xlim=(2010, 2022.5), xticks=[2010, 2014, 2018, 2022])
ins.set_title("Zoom: 2010-2022", fontsize=8.5, weight="normal")
ins.tick_params(labelsize=8, length=0)
ins.grid(axis="y", color=GRID, lw=0.6)
finish(fig, "fig3_finland_four_views",
       "Finland: six-fold growth since 1950, interrupted by the early 1990s slump",
       f"GDP per capita, 1950-2022; average annual growth {growth:.2f}%", MPD_NOTE)

# ---------------------------------------------------------------- Question 4
# 4a: all trajectories
fig, ax = plt.subplots(figsize=(10.5, 7.4))
fig.subplots_adjust(left=0.085, right=0.84, top=0.88, bottom=0.09)
for k in panel.columns.difference(COUNTRIES):
    ax.plot(panel[k], color="#d4d4d4", lw=0.6, zorder=1)
for c in COUNTRIES:
    ax.plot(panel[c], color="white", lw=4, zorder=2)
    ax.plot(panel[c], color=COLOR[c], lw=2.3, zorder=3)
ax.set_yscale("log")
ax.set_xlim(1950, 2022)
ax.set_yticks([500, 1000, 2000, 5000, 10000, 20000, 50000, 100000])
ax.yaxis.set_major_formatter(dollars)
ax.yaxis.set_minor_formatter(NullFormatter())
ax.tick_params(which="both", length=0)
ends = np.log10(panel.loc[2022, COUNTRIES].to_numpy())
for c, e, p in zip(COUNTRIES, ends, spread(ends, 0.085)):
    ax.annotate(names[c], (2022, 10 ** e), xytext=(2024, 10 ** p), va="center",
                annotation_clip=False, weight="bold" if c == FOCUS else "normal",
                arrowprops=dict(arrowstyle="-", color=COLOR[c], lw=1.5, shrinkA=1, shrinkB=0))
finish(fig, "fig4a_world_trajectories",
       "Five poorer starters climbed; Finland stayed well ahead",
       "GDP per capita on a log axis, 1950-2022; grey = the other 135 countries", MPD_NOTE)

# 4b: event time
reached = panel[COUNTRIES] >= 2 * panel.loc[1950, COUNTRIES]
assert reached.any().all()
doubling = reached.idxmax()
event = {}
for c in COUNTRIES:
    s = 100 * panel[c] / panel.at[doubling[c], c]
    s.index = s.index - doubling[c]
    event[c] = s.loc[-10:25]
fig, ax = plt.subplots(figsize=(10.5, 7))
fig.subplots_adjust(left=0.07, right=0.78, top=0.87, bottom=0.12)
ax.axvline(0, color=MUTED, lw=1, ls=(0, (4, 3)))
ax.axhline(100, color=MUTED, lw=1, ls=(0, (4, 3)))
for c in COUNTRIES:
    ax.plot(event[c], color=COLOR[c], lw=2.3)
ends = np.array([event[c].iloc[-1] for c in COUNTRIES])
for c, e, p in zip(COUNTRIES, ends, spread(ends, 17)):
    ax.annotate(f"{names[c]} ({doubling[c]})", (event[c].index[-1], e), xytext=(26.3, p), va="center",
                annotation_clip=False, weight="bold" if c == FOCUS else "normal",
                arrowprops=dict(arrowstyle="-", color=COLOR[c], lw=1.5, shrinkA=1, shrinkB=0))
ax.grid(axis="y", color=GRID, lw=0.8)
ax.set_axisbelow(True)
ax.set(xlim=(-10, 25), xticks=range(-10, 26, 5), ylim=(0, None))
ax.set_xlabel("Years since GDP per capita first reached twice its 1950 value (t = 0)")
ax.tick_params(length=0)
finish(fig, "fig4b_event_time_doubling",
       "After doubling, Botswana took off while Mongolia fell back",
       "GDP per capita, index = 100 in each country's doubling year (shown in brackets)", MPD_NOTE)

# 4c: sigma convergence (sample standard deviation, n - 1)
sd6 = log_panel[COUNTRIES].std(axis=1)
sd_world = log_panel.std(axis=1)
fig, ax = plt.subplots(figsize=(10, 6.2))
fig.subplots_adjust(left=0.07, right=0.83, top=0.86, bottom=0.11)
for s, col, lab in [(sd_world, MUTED, "All 141\ncountries"), (sd6, blue, "My six\ncountries")]:
    ax.plot(s, color=col, lw=2.4)
    ax.plot([1950, 2022], s[[1950, 2022]], "o", color=col, ms=7, mec="white", mew=1.2, clip_on=False, zorder=3)
    ax.text(2023.5, s[2022], f"{lab}\n{s[2022]:.2f}", va="center")
ax.text(1951, sd6[1950] - 0.03, f"{sd6[1950]:.2f} (six)", va="top", fontsize=9)
ax.text(1951, sd_world[1950] - 0.105, f"{sd_world[1950]:.2f} (world)", va="top", fontsize=9, color=MUTED)
ax.grid(axis="y", color=GRID, lw=0.8)
ax.set_axisbelow(True)
ax.set(xlim=(1950, 2022), ylim=(0, 1.4))
ax.tick_params(length=0)
finish(fig, "fig4c_sigma_convergence",
       "My six countries converged while the world as a whole diverged",
       "Standard deviation of log GDP per capita across countries, 1950-2022", MPD_NOTE)

# ---------------------------------------------------------------- numbers to report
print("Countries in cross-section:", len(cross), "| in panel:", panel.shape[1])
print("\nQ1 world ranks\n", rank.loc[COUNTRIES].to_string())
print("\nQ2 mean absolute Spearman correlation with the other seven\n", mean_abs.round(2).to_string())
print(f"\nQ3 base year {BASE_YEAR}; average annual growth 1950-2022: {growth:.2f}%")
print("\nQ4 doubling years\n", doubling.to_string())
print(f"Q4 SD of log GDP pc, six countries: 1950 = {sd6[1950]:.2f}, 2022 = {sd6[2022]:.2f}")
print(f"Q4 SD of log GDP pc, 141 countries: 1950 = {sd_world[1950]:.2f}, 2022 = {sd_world[2022]:.2f}")
