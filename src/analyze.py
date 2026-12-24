"""Step 3: answer the business questions."""


def average_sales(df, by):
    """Average sales per store per open day, for each group."""
    return df.groupby(by, observed=True).Sales.mean()


def promo_uplift(df):
    """How much higher are sales on promo days? Weekdays only, for a fair comparison."""
    weekdays = df[df.Date.dt.dayofweek < 5]
    means = weekdays.groupby("Promo").Sales.mean()
    if not {0, 1} <= set(means.index):
        return None
    return means[1] / means[0] - 1
