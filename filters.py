"""Data loading, cleaning and sidebar filtering."""
from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st

DATA_PATH = Path(__file__).parent / "data" / "hotels.csv"


def clean_data(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.drop_duplicates().copy()
    df["children"] = df["children"].fillna(0).astype(int)
    df["country"] = df["country"].fillna("Unknown")
    # agent/company are ID codes: missing means the booking had none
    for col in ("agent", "company"):
        df[col] = df[col].fillna(0).astype(int).astype(str).replace("0", "None")
    df["meal"] = df["meal"].replace("Undefined", "SC")  # both mean no meal package
    df["arrival_date"] = pd.to_datetime(
        df["arrival_date_year"].astype(str) + "-" + df["arrival_date_month"]
        + "-" + df["arrival_date_day_of_month"].astype(str), format="%Y-%B-%d")
    df["total_nights"] = df["stays_in_weekend_nights"] + df["stays_in_week_nights"]
    df["total_guests"] = df[["adults", "children", "babies"]].sum(axis=1)
    # Remove impossible records: nobody staying, negative or absurd nightly rate
    df = df[(df["total_guests"] > 0) & df["adr"].between(0, 1000)]
    df["status"] = np.where(df["is_canceled"] == 1, "Cancelled", "Not cancelled")
    return df.reset_index(drop=True)


@st.cache_data
def load_data():
    raw = pd.read_csv(DATA_PATH)
    return clean_data(raw), len(raw)


def sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
    # Changing the version gives every widget a new key, which resets it
    v = st.session_state.setdefault("v", 0)
    sb = st.sidebar
    sb.header("Filters")
    sb.button("Reset all filters", on_click=lambda: st.session_state.update(v=v + 1),
              width="stretch")

    lo, hi = df["arrival_date"].min().date(), df["arrival_date"].max().date()
    dates = sb.date_input("Arrival date range", (lo, hi), lo, hi, key=f"date{v}")

    hotels = sb.multiselect("Hotel type (empty = all)", sorted(df["hotel"].unique()), key=f"hotel{v}")

    # Any text or numeric column can be filtered, including columns added later
    cats = [c for c in df.select_dtypes(exclude=["number", "datetime"]) if c != "hotel"]
    col = sb.selectbox("Multi-select column", cats,
                       index=cats.index("country") if "country" in cats else 0, key=f"col{v}")
    values = sb.multiselect(f"Values of {col}", sorted(df[col].astype(str).unique()), key=f"val{v}{col}")

    nums = list(df.select_dtypes("number"))
    num = sb.selectbox("Numeric column", nums,
                       index=nums.index("adr") if "adr" in nums else 0, key=f"num{v}")
    nmin, nmax = float(df[num].min()), float(df[num].max())
    rng = (nmin, nmax)
    if nmin < nmax:
        rng = sb.slider(f"Range of {num}", nmin, nmax, rng, key=f"rng{v}{num}")

    text = sb.text_input("Search all text columns", key=f"txt{v}").strip()

    mask = df[num].between(*rng)
    if len(dates) == 2:  # only one date is set while the user is still picking
        mask &= df["arrival_date"].between(pd.Timestamp(dates[0]), pd.Timestamp(dates[1]))
    if hotels:
        mask &= df["hotel"].isin(hotels)
    if values:
        mask &= df[col].astype(str).isin(values)
    out = df[mask]
    if text and not out.empty:
        hit = np.zeros(len(out), dtype=bool)
        for c in out.select_dtypes(exclude=["number", "datetime"]):
            hit |= out[c].astype(str).str.contains(text, case=False, regex=False).to_numpy()
        out = out[hit]
    return out
