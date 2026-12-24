# Power BI dashboard: build steps

Needs Power BI Desktop (Windows).

## 1. Load the data
1. **Get data > Text/CSV**, choose `train.csv`, then click **Transform Data**.
2. In Power Query, use **New Source > Text/CSV** to add `store.csv`.
3. Name the queries `train` and `store`.

## 2. Clean in Power Query
1. Set the types:

| Table | Column | Type |
|---|---|---|
| train | `Date` | Date |
| train | `Store`, `Sales`, `Customers`, `Open`, `Promo` | Whole number |
| train | `StateHoliday` | Text |
| store | `Store` | Whole number |
| store | `CompetitionDistance` | Decimal number |

2. In `train`, keep rows where `Open` = 1 and `Sales` is greater than 0.
3. Leave empty `CompetitionDistance` values empty (not 0).
4. Click **Close & Apply**.

## 3. Create the date table
**Modeling > New table**:

    Dates =
    ADDCOLUMNS(
        CALENDAR(MIN(train[Date]), MAX(train[Date])),
        "Year", YEAR([Date]),
        "Month", FORMAT([Date], "YYYY-MM"),
        "Weekday", FORMAT([Date], "ddd"),
        "Weekday No", WEEKDAY([Date], 2)
    )

Then select `Weekday` and **Sort by column > Weekday No**. Mark `Dates` as a date table.

## 4. Connect the tables
In **Model view** (filter direction: Single):

| One side | Many side |
|---|---|
| `Dates[Date]` | `train[Date]` |
| `store[Store]` | `train[Store]` |

## 5. Add two columns
**New column** in `train`:

    Promo Label = IF(train[Promo] = 1, "Promo", "No promo")

**New column** in `store`:

    Distance Group =
    SWITCH(TRUE(),
        ISBLANK(store[CompetitionDistance]), "Unknown",
        store[CompetitionDistance] <= 1000, "1: Up to 1 km",
        store[CompetitionDistance] <= 5000, "2: 1-5 km",
        store[CompetitionDistance] <= 10000, "3: 5-10 km",
        "4: Over 10 km"
    )

## 6. Create the measures
**New measure**, one at a time:

    Total Sales = SUM(train[Sales])

    Avg Sales per Store Day = AVERAGE(train[Sales])

    Sales per Customer = DIVIDE([Total Sales], SUM(train[Customers]))

    Promo Avg =
    CALCULATE([Avg Sales per Store Day], train[Promo] = 1,
        KEEPFILTERS(Dates[Weekday No] <= 5))

    No Promo Avg =
    CALCULATE([Avg Sales per Store Day], train[Promo] = 0,
        KEEPFILTERS(Dates[Weekday No] <= 5))

    Promo Difference % = DIVIDE([Promo Avg], [No Promo Avg]) - 1

Format `Promo Difference %` as a percentage.

## 7. Build three pages

### Page 1: Overview
| Visual | Fields |
|---|---|
| Four cards | `Total Sales`, `Avg Sales per Store Day`, `Sales per Customer`, `Promo Difference %` |
| Line chart | X: `Dates[Month]`, Y: `Total Sales` |

### Page 2: Promotions
| Visual | Fields |
|---|---|
| Column chart, visual filter `Weekday No` 1-5 | X: `train[Promo Label]`, Y: `Avg Sales per Store Day` |
| Clustered column chart | X: `store[StoreType]`, Y: `Promo Avg`, `No Promo Avg` |
| Table | `store[Store]`, `Promo Difference %` |

### Page 3: Stores
| Visual | Fields |
|---|---|
| Column chart | X: `Dates[Weekday]`, Y: `Avg Sales per Store Day` |
| Column chart | X: `store[StoreType]`, Y: `Avg Sales per Store Day` |
| Column chart | X: `store[Distance Group]`, Y: `Avg Sales per Store Day` |
| Bar chart, Top N filter = 10 | Y: `store[Store]`, X: `Avg Sales per Store Day` |

## 8. Finish
- Slicers: `Dates[Year]` and `store[StoreType]` (sync them across all pages).
- Add a text box under each title saying what the chart shows.
- Colours: page `#FAFBFD`, text `#3F5168`, charts `#7BA7D7`, `#9C8AC9`, `#72B5A4`, `#D9A56C`.

## 9. Check
Compare the cards with query C1 and the promo averages with query C4 in the SQL file.