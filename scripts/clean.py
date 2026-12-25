import pandas as pd

RAW, OUT = "data/raw", "data/clean"

def read(name):
    # zip codes stay text so leading zeros are not lost
    zips = {"customer_zip_code_prefix": str, "seller_zip_code_prefix": str,
            "geolocation_zip_code_prefix": str}
    return pd.read_csv(f"{RAW}/{name}.csv", dtype=zips)

orders    = read("olist_orders_dataset")
items     = read("olist_order_items_dataset")
customers = read("olist_customers_dataset")
products  = read("olist_products_dataset")
sellers   = read("olist_sellers_dataset")
reviews   = read("olist_order_reviews_dataset")
geo       = read("olist_geolocation_dataset")
names     = read("product_category_name_translation")

# 1. Orders: fix dates, drop rows without IDs
orders = orders.dropna(subset=["order_id", "customer_id"]).drop_duplicates("order_id")
for col in ["order_purchase_timestamp", "order_delivered_customer_date",
            "order_estimated_delivery_date"]:
    orders[col] = pd.to_datetime(orders[col], errors="coerce")

# 2. New features (blank if the order was never delivered)
bought    = orders["order_purchase_timestamp"].dt.normalize()
delivered = orders["order_delivered_customer_date"].dt.normalize()
promised  = orders["order_estimated_delivery_date"].dt.normalize()
orders["delivery_time_days"]  = (delivered - bought).dt.days.astype("Int64")
orders["estimated_days"]      = (promised - bought).dt.days.astype("Int64")
orders["delay_days"]          = (delivered - promised).dt.days.astype("Int64")

# 3. Reviews: fill empty comments, keep the latest review per order
reviews["review_comment_message"] = reviews["review_comment_message"].fillna("No comment")
reviews = reviews.sort_values("review_answer_timestamp").drop_duplicates("order_id", keep="last")

order_facts = orders.merge(reviews[["order_id", "review_score"]], on="order_id", how="left")
order_facts["review_score"] = order_facts["review_score"].astype("Int64")
order_facts = order_facts[[
    "order_id", "customer_id", "order_status", "order_purchase_timestamp",
    "delivery_time_days", "estimated_days", "delay_days", "review_score"]]

# 4. Sales lines: one row per order + product + seller, with a quantity
sales = (items.dropna(subset=["order_id"])
         .groupby(["order_id", "product_id", "seller_id"], as_index=False)
         .agg(quantity=("order_item_id", "count"),
              price=("price", "sum"),
              freight_value=("freight_value", "sum")))
sales = sales.merge(orders[["order_id", "customer_id", "order_purchase_timestamp"]], on="order_id")
sales["date_key"] = sales["order_purchase_timestamp"].dt.strftime("%Y%m%d").astype(int)
sales = sales.drop(columns="order_purchase_timestamp")
sales[["price", "freight_value"]] = sales[["price", "freight_value"]].round(2)

# 5. Dimensions
products = products.merge(names, on="product_category_name", how="left")
products["product_category"] = (products["product_category_name_english"]
                                .fillna(products["product_category_name"])
                                .fillna("unknown"))
products = products[["product_id", "product_category"]]

customers = customers[["customer_id", "customer_unique_id", "customer_zip_code_prefix",
                       "customer_city", "customer_state"]]
sellers = sellers[["seller_id", "seller_zip_code_prefix", "seller_city", "seller_state"]]

# one row per zip code; ignore points that are outside Brazil
geo = geo[geo["geolocation_lat"].between(-34, 6) & geo["geolocation_lng"].between(-74, -34)]
geo = (geo.groupby("geolocation_zip_code_prefix", as_index=False)
       .agg(lat=("geolocation_lat", "mean"), lng=("geolocation_lng", "mean"),
            state=("geolocation_state", "first"))
       .rename(columns={"geolocation_zip_code_prefix": "zip_prefix"}))

days = pd.date_range(orders["order_purchase_timestamp"].min().normalize(),
                     orders["order_purchase_timestamp"].max().normalize())
dates = pd.DataFrame({"date_key": days.strftime("%Y%m%d").astype(int),
                      "full_date": days.date, "year": days.year,
                      "month": days.month, "day_name": days.day_name()})

tables = {"dim_date": dates, "dim_customers": customers, "dim_products": products,
          "dim_sellers": sellers, "dim_geolocation": geo,
          "fact_order_delivery": order_facts, "fact_orders": sales}
for name, df in tables.items():
    df.to_csv(f"{OUT}/{name}.csv", index=False)
    print(f"{name:22} {len(df):>8} rows")
