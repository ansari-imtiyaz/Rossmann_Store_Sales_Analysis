"""Step 2: clean the raw data and join the two tables."""
import pandas as pd

WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
DISTANCE_LABELS = ["Under 1 km", "1-5 km", "5-10 km", "Over 10 km", "Unknown"]


def clean_data(sales, stores):
    stores = stores.copy()
    # Keep stores with a missing competitor distance, but label them clearly
    stores["distance_group"] = pd.cut(
        stores.CompetitionDistance, [0, 1000, 5000, 10000, float("inf")],
        labels=DISTANCE_LABELS[:4], include_lowest=True,
    ).cat.add_categories("Unknown").fillna("Unknown")

    # Closed days have no sales. Including them would pull every average down.
    open_days = sales[(sales.Open == 1) & (sales.Sales > 0)]

    df = open_days.merge(stores, on="Store", how="left", validate="many_to_one")
    df["year"] = df.Date.dt.year
    df["month"] = df.Date.dt.to_period("M").dt.to_timestamp()
    df["weekday"] = df.Date.dt.dayofweek.map(dict(enumerate(WEEKDAYS)))
    df["promo"] = df.Promo.map({0: "No promo", 1: "Promo"})
    return df
