# Hotel Booking Insights

An interactive Streamlit dashboard about bookings at a city hotel and a resort hotel in Portugal (arrivals July 2015 to August 2017).

## Run it
    pip install -r requirements.txt
    streamlit run app.py

## Dataset
- File: `data/hotels.csv` (119,390 rows, 32 columns)
- Source: https://github.com/rfordatascience/tidytuesday/tree/master/data/2020/2020-02-11
- Original authors: Antonio, Almeida and Nunes, "Hotel booking demand datasets", Data in Brief, 2019, https://doi.org/10.1016/j.dib.2018.11.126
- License: CC BY 4.0

## Cleaning
- Removed 31,994 exact duplicate rows. There is no booking ID, so some could be real identical group bookings; this is a limitation.
- Filled missing children (0), country (Unknown), agent and company (None).
- Merged meal code `Undefined` into `SC` (no meal package).
- Built `arrival_date`, `total_nights`, `total_guests` and `status`.
- Removed bookings with no guests, or a daily rate below 0 or above 1000. Result: 87,228 rows.

## Main insights
1. 27.5% of bookings were cancelled: 30.1% at the city hotel and 23.5% at the resort.
2. Online travel agents bring the most bookings and cancel often (35.4%), compared with 14.7% for direct bookings.
3. Cancelled bookings were made earlier: median lead time 80 days against 38.
4. Resort prices are strongly seasonal, averaging about €188 in August and €49 in January.
5. Portugal (31%), the UK (12%) and France (10%) are the largest guest markets.

These show associations, not causes.

## Structure
`app.py` layout, `charts.py` ten charts, `filters.py` cleaning and filters, `notebooks/analysis.ipynb` EDA.

New text or numeric columns in a replacement dataset appear in the filters and heatmap automatically. The core hotel columns are still required.
