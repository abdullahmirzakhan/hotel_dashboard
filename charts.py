"""One function per chart; each takes a DataFrame and returns a figure."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns

COLORS = ["#0F6E78", "#E4825B", "#E9B949", "#5B7DB1", "#8AAE92", "#9C6B98"]
HOTEL_COLORS = {"City Hotel": COLORS[0], "Resort Hotel": COLORS[1]}
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
sns.set_theme(style="whitegrid", palette=COLORS, font_scale=1.05)


def _new(title, xlabel="", ylabel="", size=(7, 4.6)):
    fig, ax = plt.subplots(figsize=size)
    ax.set_title(title, loc="left", fontweight="bold", pad=12)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    return fig, ax


def _done(fig):
    fig.tight_layout()
    return fig


def pie(df):
    fig, ax = _new("Share of bookings by market segment")
    s = df["market_segment"].value_counts()
    if len(s) > 5:  # group small slices so labels do not overlap
        top = s.head(5).copy()
        top["Other"] = s.iloc[5:].sum()
        s = top
    wedges, _, _ = ax.pie(s, autopct=lambda p: f"{p:.0f}%" if p >= 4 else "",
                          colors=COLORS, startangle=90, pctdistance=0.75)
    ax.legend(wedges, s.index, loc="center left", bbox_to_anchor=(0.95, 0.5))
    return _done(fig)


def histogram(df, col):
    fig, ax = _new(f"Distribution of {col}", col, "Bookings")
    data = df[col].dropna()
    data = data[data <= data.quantile(0.99)]
    sns.histplot(data, bins=40, ax=ax, color=COLORS[0])
    ax.axvline(data.median(), color=COLORS[1], ls="--", label=f"Median {data.median():.0f}")
    ax.legend()
    return _done(fig)


def line(df):
    fig, ax = _new("Average daily rate by arrival month", "Month", "Average daily rate")
    m = df.groupby([df["arrival_date"].dt.to_period("M").dt.to_timestamp(), "hotel"])["adr"].mean().unstack()
    for h in m:
        ax.plot(m.index, m[h], marker="o", ms=4, label=h, color=HOTEL_COLORS.get(h))
    ax.legend()
    ax.tick_params(axis="x", rotation=45)
    return _done(fig)


def bar(df):
    fig, ax = _new("Cancellation rate by market segment", "Cancelled (%)", "")
    s = df.groupby("market_segment")["is_canceled"].agg(["mean", "size"])
    s = s[s["size"] >= min(30, s["size"].max())].sort_values("mean")
    ax.barh(s.index, s["mean"] * 100, color=COLORS[0])
    return _done(fig)


def scatter(df):
    fig, ax = _new("Lead time vs daily rate", "Lead time (days)", "Average daily rate")
    d = df.sample(min(len(df), 3000), random_state=1)
    sns.scatterplot(data=d, x="lead_time", y="adr", hue="hotel", palette=HOTEL_COLORS,
                    s=14, alpha=0.5, ax=ax)
    return _done(fig)


def box(df, col):
    fig, ax = _new(f"Spread of {col} by hotel", "Hotel", col)
    sns.boxplot(data=df, x="hotel", y=col, hue="hotel", palette=HOTEL_COLORS,
                legend=False, ax=ax, fliersize=2)
    return _done(fig)


def heatmap(df):
    num = df.select_dtypes("number")
    num = num.loc[:, num.nunique() > 1]
    fig, ax = _new("Correlation between numeric features", size=(12, 8))
    if num.shape[1] > 1:
        corr = num.corr()
        sns.heatmap(corr, mask=np.triu(np.ones_like(corr, dtype=bool), 1), cmap="BrBG",
                    center=0, vmin=-1, vmax=1, annot=True, fmt=".1f",
                    annot_kws={"size": 7}, ax=ax, cbar_kws={"label": "Correlation"})
    return _done(fig)


def area(df):
    fig, ax = _new("Cumulative bookings over time", "Arrival date", "Total bookings")
    daily = df.groupby(["arrival_date", "hotel"]).size().unstack(fill_value=0).cumsum()
    ax.stackplot(daily.index, daily.T.values, labels=daily.columns,
                 colors=[HOTEL_COLORS.get(h) for h in daily.columns], alpha=0.85)
    ax.legend(loc="upper left")
    ax.tick_params(axis="x", rotation=45)
    return _done(fig)


def count(df):
    fig, ax = _new("Bookings by arrival month", "Month", "Bookings")
    d = df.assign(month=df["arrival_date"].dt.strftime("%b"))
    sns.countplot(data=d, x="month", order=MONTHS, hue="hotel", palette=HOTEL_COLORS, ax=ax)
    return _done(fig)


def violin(df):
    fig, ax = _new("Length of stay by hotel and outcome", "Hotel", "Nights")
    d = df[df["total_nights"] <= 14]
    sns.violinplot(data=d, x="hotel", y="total_nights", hue="status", cut=0,
                   palette=[COLORS[0], COLORS[1]], hue_order=["Not cancelled", "Cancelled"], ax=ax)
    ax.legend(title="")
    return _done(fig)
