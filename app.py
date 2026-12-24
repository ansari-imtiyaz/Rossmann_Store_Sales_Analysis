"""Rossmann store sales: interactive dashboard.

Run:  streamlit run app.py

  1. Load and check   (src/load_data.py)
  2. Clean and join   (src/clean_data.py)
  3. Analyse          (src/analyze.py)
  4. Show             (this file)
"""
import streamlit as st

from src.analyze import average_sales, promo_uplift
from src.clean_data import DISTANCE_LABELS, WEEKDAYS, clean_data
from src.load_data import DATA, check_data, load_data

st.set_page_config(page_title="Rossmann sales", layout="wide")

missing = [name for name in ("train.csv", "store.csv") if not (DATA / name).exists()]
if missing:
    st.error(f"Missing in the data folder: {', '.join(missing)}. See README.md.")
    st.stop()


@st.cache_data  # read and clean once, not after every click
def get_data():
    sales, stores = load_data()
    check_data(sales, stores)
    return clean_data(sales, stores)


df = get_data()

st.sidebar.header("Filters")
years = sorted(df.year.unique().tolist())
chosen_years = st.sidebar.multiselect("Year", years, default=years)
types = sorted(df.StoreType.unique().tolist())
chosen_types = st.sidebar.multiselect("Store type", types, default=types)
store_ids = sorted(df.Store.unique().tolist())
chosen_stores = st.sidebar.multiselect("Store number (empty = all)", store_ids)

view = df[df.year.isin(chosen_years) & df.StoreType.isin(chosen_types)]
if chosen_stores:
    view = view[view.Store.isin(chosen_stores)]

st.title("Rossmann store sales", anchor=False)
st.caption("Open days only. Data: Kaggle, Rossmann Store Sales.")

if view.empty:
    st.warning("No sales match these filters.")
    st.stop()

uplift = promo_uplift(view)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total sales", f"{view.Sales.sum() / 1e6:,.1f} M")
c2.metric("Average sales per store-day", f"{view.Sales.mean():,.0f}")
c3.metric("Sales per customer", f"{view.Sales.sum() / view.Customers.sum():,.2f}")
c4.metric("Sales difference on promo days", "n/a" if uplift is None else f"{uplift:+.1%}")

with st.expander("What do these four figures mean?"):
    st.markdown("""
- **Total sales:** all sales for your selection, in millions.
- **Average sales per store-day:** what one store sold on one open day, on average.
- **Sales per customer:** total sales divided by the number of customers.
- **Sales difference on promo days:** how much higher or lower average sales were with a promo,
  comparing Monday to Friday only.
""")


def chart(column, title, message, data, kind="bar", color="#7BA7D7"):
    """Title, a message saying what the chart shows, then the chart."""
    column.subheader(title, anchor=False)
    column.caption(message)
    if kind == "line":
        column.line_chart(data, color=color)
    else:
        column.bar_chart(data, color=color, sort=False)


chart(st, "Total sales by month",
      "**What it shows:** total sales in each month, so you can see the trend and busy seasons. "
      "July to December 2014 has about 180 fewer stores in the data, so the lower totals "
      "there do not show a real fall.",
      view.groupby("month").Sales.sum(), kind="line", color="#9C8AC9")

left, right = st.columns(2)
chart(left, "Average sales by weekday",
      "**What it shows:** average sales of one open store on each day of the week. It mixes promo "
      "and non-promo days. Saturdays have no promos, and few stores open on Sunday.",
      average_sales(view, "weekday").reindex(WEEKDAYS).dropna())
chart(right, "Promo and non-promo days",
      "**What it shows:** average sales per store-day with and without a promo, Monday to Friday. "
      "A taller promo bar means higher sales on those days, not proof that the promo caused it.",
      average_sales(view[view.Date.dt.dayofweek < 5], "promo"), color="#72B5A4")

left, right = st.columns(2)
chart(left, "Average sales by store type",
      "**What it shows:** average sales per store-day for store types a to d. Type b is high "
      "but has only 17 stores, so compare it with care.",
      average_sales(view, "StoreType"), color="#D9A56C")
chart(right, "Average sales by distance to competitor",
      "**What it shows:** average sales per store-day, grouped by how far away the nearest "
      "competitor is. Location also affects sales, so distance may not be the reason.",
      average_sales(view, "distance_group").reindex(DISTANCE_LABELS).dropna(), color="#9C8AC9")