# Rossmann Store Sales Analysis

**What goes with higher daily sales, and where should promotions be focused?**

An analysis of 1,017,209 daily records from 1,115 stores (January 2013 to July 2015),
using SQL, Python and an interactive Streamlit dashboard.

## Key results
| Topic             | Result                                                              |
|-------------------|---------------------------------------------------------------------|
| Promotions        | Weekday sales were **39% higher** on promo days                     |
| Best promo day    | Difference was largest on Monday (57%), smallest on Friday (22%)    |
| Growth            | Same 1,111 stores: **+5.7%**, January-July 2015 vs 2013             |
| Store performance | Best store sold about **8 times** more per day than the lowest      |
| Data quality      | Late-2014 sales drop is mainly due to about 180 missing stores      |

## Recommendations
| Recommendation                                             | Evidence                                              | Risk or next step                          |
|------------------------------------------------------------|-------------------------------------------------------|--------------------------------------------|
| Test more promotion early in the week                      | Difference falls from 57% (Monday) to 22% (Friday)    | Run a controlled test and check profit     |
| Trial extra promotions in stores 198 and 543               | Low sales, but about double on promo days             | The effect may not repeat with more promos |
| Plan stock and staff early for December                    | Sales rose 17-18% over November in 2013 and 2014      | Check by store type                        |
| Review the lowest-selling stores                           | Bottom 10 average about 2,700-3,200 per day           | Compare location and store size            |
| Study type b stores before copying them                    | Far more customers than other types                   | Only 17 stores                             |

## Detailed findings
Total sales: 5.87 billion. Average per store per open day: 6,956. Sales per customer: 9.12.

### 1. Promotions
- Monday to Friday, promo days averaged 8,229 against 5,929 without (+39%).
- Customers were about 20% higher and sales per customer about 16% higher.
- Store types a, c and d showed a 38-42% difference; type b showed 20%.
- Stores 198 (+102%) and 543 (+98%) are also among the 10 lowest sellers.

### 2. Weekdays
| Day       | Without promo | With promo | Difference |
|-----------|---------------|------------|------------|
| Monday    | 6,223         | 9,773      | +57%       |
| Tuesday   | 5,716         | 8,278      | +45%       |
| Wednesday | 5,618         | 7,686      | +37%       |
| Thursday  | 5,751         | 7,599      | +32%       |
| Friday    | 6,344         | 7,744      | +22%       |
| Saturday  | 5,875         | no promos  | -          |

Saturday has the lowest overall weekday average, but only because it has no promos.
Without promos, it is higher than Tuesday, Wednesday and Thursday.

### 3. Season and growth
- December sales rose 18% (2013) and 17% (2014) compared with November.
- Comparing only the 1,111 stores with data in every month of January-July in both years,
  sales grew 5.7% from 2013 to 2015.

### 4. Store types
| Type | Customers per day | Sales per customer |
|------|-------------------|--------------------|
| a    | 795               | 8.71               |
| b    | 2,022             | 5.06               |
| c    | 816               | 8.50               |
| d    | 606               | 11.25              |

Type b has many visitors who spend less each. Type d has fewer visitors who spend more.

### 5. Competition and holidays
- Stores with a competitor within 1 km averaged 7,302, against about 6,750-6,850 farther away.
  Location may explain this.
- Outside state holidays, sales were about 4% higher during school holidays.
- State-holiday samples are small and uneven, so no conclusion is drawn.

## Data observations and cleaning
| Observation                                         | Action                                  |
|-----------------------------------------------------|-----------------------------------------|
| No duplicate store-days                             | None needed                             |
| No closed days with sales, or sales without customers | None needed                           |
| 172,817 closed store-days                           | Excluded                                |
| 54 open days with no sales                          | Excluded                                |
| 3 stores without competitor distance                | Kept as "Unknown"                       |
| `StateHoliday` mixes numbers and letters            | Read as text                            |
| 181 stores have missing days                        | Like-for-like comparison for growth     |
| Only 934-935 stores from July to December 2014      | Not interpreted as a fall in sales      |

Cleaned data: **844,338** open store-days.

## Project structure
| Path                        | Purpose                                  |
|-----------------------------|------------------------------------------|
| `sql/rossmann_analysis.sql` | Data checks, cleaning view and analysis  |
| `sql/extra_checks.sql`      | Checks that test the findings            |
| `run_sql.py`                | Loads the CSV files and runs the SQL     |
| `src/`                      | Python loading, cleaning and analysis    |
| `app.py`                    | Interactive Streamlit dashboard          |
| `powerbi/`                  | Power BI build guide and DAX measures    |

## Data
This project uses data from the
[Rossmann Store Sales competition on Kaggle](https://www.kaggle.com/c/rossmann-store-sales),
sponsored by Dirk Rossmann GmbH.

**The dataset is not included in this repository**, because the competition rules do not allow participants to publish or redistribute it. To run the project, sign in to Kaggle, accept the competition rules, download `train.csv` and`store.csv`, and put both in the `data/` folder.

Note: This is a personal learning project and is not affiliated with or endorsed by Rossmann or Kaggle.

## Store types
The store types (a to d) are anonymised in the data, so the analysis compares their behaviour,such as customer numbers and sales per customer, without assuming what each type means. The store types (a to d) are anonymised, so I compared their behaviour. Type b has far more customers but lower sales per customer. The data does not explain why.

## How to run
1. Download `train.csv` and `store.csv` from
   [Kaggle](https://www.kaggle.com/c/rossmann-store-sales) (sign in and accept the rules).
2. Put both files in `data/`.
3. In the project folder, run:

       python -m venv .venv
       # Windows:      .venv\Scripts\Activate.ps1
       # Mac or Linux: source .venv/bin/activate
       python -m pip install -r requirements.txt
       python run_sql.py
       python -m streamlit run app.py

On Mac or Linux, use `python3` if `python` is not found.
The data is not included in this repository.

## What I learned
- Check for missing stores before explaining a change in total sales.
- Compare like with like: promo effects can distort weekday averages.
- A difference between groups does not prove a cause.
- Read a dataset's usage rules before publishing anything.

## Limits
- Historical competition data; it does not describe the company today.
- Differences between groups are not proof of cause.
- No profit, promotion cost or store size information.
- Averages by weekday and store type combine stores of very different sizes.