# Olist E-Commerce Sales Analytics and Forecasting

An end-to-end project on the Brazilian E-Commerce Public Dataset by Olist (Kaggle): data cleaning, a PostgreSQL star schema, SQL analysis, a 30-day sales forecast and a two-page dashboard.

**Tools:** Python (pandas, SQLAlchemy, Prophet, Streamlit, Plotly), PostgreSQL

## Dashboard

![Executive overview](screenshots/overview.png)
![Operations and customers](screenshots/operations.png)

## Key numbers

| Measure | Value |
| --- | --- |
| Revenue (price + freight) | R$ 15,735,527 |
| Orders | 98,199 |
| Average order value | R$ 160.24 |
| On-time delivery | 93.2% |

## Findings

- **Late delivery and reviews:** orders more than 2 days late got 1-star reviews 63.2% of the time, against 6.6% for on-time orders.
- **Shipping cost:** average freight per item was R$ 36.85 in the North and R$ 21.22 in the South.
- **Sales growth:** revenue rose 53.3% in November 2017. The peak day was Black Friday, 24 November 2017 (about R$ 178,000).
- **Repeat customers:** only 3.0% of customers ordered more than once.
- **Delivery by state:** Alagoas had the lowest on-time rate, 78.6%.

These are associations in the data and do not prove cause.

## Forecast

Prophet was tested on the last 30 days against a simple 28-day average.

| Method | Average daily error |
| --- | --- |
| Prophet | R$ 11,834 |
| Simple average | R$ 12,162 |

Prophet was only about 3% better, so the forecast is a rough guide. Data after 22 August 2018 looks incomplete and is excluded from the forecast.

## Database design

- Fact tables: `fact_orders` (one row per order, product and seller), `fact_order_delivery` (one row per order)
- Dimension tables: `dim_customers`, `dim_products`, `dim_sellers`, `dim_date`, `dim_geolocation`

## How to run (Windows)

1. Install Python and PostgreSQL.
2. In SQL Shell (psql), run:
   ```sql
   CREATE USER analyst WITH PASSWORD 'analyst123';
   CREATE DATABASE olist OWNER analyst;
   ```
   The password is for local practice only.
3. Download the dataset from Kaggle and put the CSV files in `data/raw`.
4. In the project folder:
   ```
   mkdir data\clean
   python -m venv .venv
   .venv\Scripts\activate
   pip install pandas numpy sqlalchemy psycopg2-binary prophet streamlit plotly
   python scripts\clean.py
   python scripts\load.py
   python scripts\forecast.py
   streamlit run scripts\app.py
   ```

SQL analysis queries are in `sql_queries/`.
