"""Hotel Booking Insights dashboard. Run with: streamlit run app.py"""
import matplotlib.pyplot as plt
import streamlit as st

import charts
from filters import load_data, sidebar_filters

st.set_page_config(page_title="Hotel Booking Insights", page_icon="🏨", layout="wide")


def show(fig):
    st.pyplot(fig)
    plt.close(fig)


df, raw_rows = load_data()
data = sidebar_filters(df)

st.title("Hotel Booking Insights")
st.write("When do guests book, what do they pay and who cancels? Explore arrivals at a "
         "city hotel and a resort hotel in Portugal, 2015 to 2017. Use the sidebar to filter.")

if data.empty:
    st.warning("No bookings match these filters. Widen a range or press Reset all filters.")
    st.stop()

st.markdown("""<style>
[data-testid="stMetricValue"] {font-size: 1.6rem;}
[data-testid="stMetricLabel"] * {white-space: normal; overflow: visible;}
</style>""", unsafe_allow_html=True)
k = st.columns(3) + st.columns(2)  # two rows, so each card has enough room
k[0].metric("Bookings", f"{len(data):,}", border=True)
k[1].metric("Cancellation rate", f"{data['is_canceled'].mean():.1%}", border=True)
k[2].metric("Average daily rate", f"€{data['adr'].mean():.2f}", border=True)
k[3].metric("Highest daily rate", f"€{data['adr'].max():.0f}", border=True)
k[4].metric("Average stay", f"{data['total_nights'].mean():.1f} nights", border=True)
st.caption(f"Lowest daily rate in view: €{data['adr'].min():.2f}. "
           f"Cleaning kept {len(df):,} of {raw_rows:,} raw rows.")

demand, price, cancel, explore = st.tabs(
    ["Demand", "Pricing", "Guests and cancellations", "Relationships and data"])
numeric = [c for c in ("adr", "lead_time", "total_nights", "total_guests") if c in data]
numeric += [c for c in data.select_dtypes("number") if c not in numeric]

with demand:
    a, b = st.columns(2)
    with a:
        show(charts.count(data))
    with b:
        show(charts.area(data))
with price:
    a, b = st.columns(2)
    with a:
        show(charts.line(data))
        col = st.selectbox("Histogram column", numeric, index=1)
        show(charts.histogram(data, col))
    with b:
        show(charts.scatter(data))
        col = st.selectbox("Box plot column", numeric)
        show(charts.box(data, col))
with cancel:
    a, b = st.columns(2)
    with a:
        show(charts.pie(data))
        show(charts.violin(data))
    with b:
        show(charts.bar(data))
with explore:
    show(charts.heatmap(data))
    st.subheader("Filtered records (first 500)")
    st.dataframe(data.head(500))
    st.download_button("Download filtered data", data.to_csv(index=False),
                       "filtered_bookings.csv", "text/csv")
