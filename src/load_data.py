"""Step 1: load the two Kaggle files and check them."""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"


def load_data():
    # StateHoliday mixes numbers and letters, so read it as text
    sales = pd.read_csv(DATA / "train.csv", parse_dates=["Date"], dtype={"StateHoliday": str})
    stores = pd.read_csv(DATA / "store.csv")
    return sales, stores


def check_data(sales, stores):
    # One row per store and day, and one row per store
    assert not sales.duplicated(["Store", "Date"]).any(), "duplicate store-days"
    assert stores.Store.is_unique, "duplicate stores"
    assert sales.Store.isin(stores.Store).all(), "sales for an unknown store"
    assert (sales.Sales >= 0).all(), "negative sales"
