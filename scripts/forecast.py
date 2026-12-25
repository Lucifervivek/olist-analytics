import pandas as pd
from prophet import Prophet
from db import engine

daily = pd.read_sql("""
    SELECT full_date AS ds, SUM(revenue) AS y FROM v_sales
    WHERE full_date BETWEEN '2017-01-01' AND '2018-08-22'
    GROUP BY full_date ORDER BY full_date""", engine, parse_dates=["ds"])

# a day with no sales is a real 0, not a missing row
daily = daily.set_index("ds").asfreq("D", fill_value=0).reset_index()
daily["y"] = daily["y"].astype(float)

def new_model():
    black_friday = pd.DataFrame({"holiday": "black_friday",
                                 "ds": pd.to_datetime(["2017-11-24"]),
                                 "lower_window": 0, "upper_window": 3})
    # under 2 years of data, so no yearly pattern
    return Prophet(yearly_seasonality=False, daily_seasonality=False,
                   holidays=black_friday)

# Test: hide the last 30 days, predict them, compare
train, test = daily[:-30], daily[-30:]
pred = new_model().fit(train).predict(test[["ds"]])
model_error = (test["y"].values - pred["yhat"].values).__abs__().mean()
naive_error = (test["y"] - train["y"][-28:].mean()).abs().mean()
print(f"Average daily error, Prophet:       {model_error:,.0f}")
print(f"Average daily error, simple average: {naive_error:,.0f}")

# Final model on all the data, then 30 days ahead
model = new_model().fit(daily)
future = model.make_future_dataframe(periods=30)
out = model.predict(future)[["ds", "yhat", "yhat_lower", "yhat_upper"]]
out = out.merge(daily, on="ds", how="left")
out.to_sql("forecast_daily", engine, if_exists="replace", index=False)
print("Saved table forecast_daily")
