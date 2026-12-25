import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import text
from db import engine

st.set_page_config(page_title="Olist Sales", layout="wide")

@st.cache_data
def q(sql):
    return pd.read_sql(text(sql), engine)

page = st.sidebar.radio("Page", ["Executive overview", "Operations and customers"])

if page == "Executive overview":
    st.title("Executive overview")
    k = q("""SELECT SUM(revenue) AS revenue, COUNT(DISTINCT order_id) AS orders
             FROM v_sales""").iloc[0]
    on_time = q("""SELECT 100.0 * AVG((delay_days <= 0)::int) AS pct
                   FROM fact_order_delivery
                   WHERE order_status = 'delivered'""").iloc[0]["pct"]
    a, b, c, d = st.columns(4)
    a.metric("Total revenue", f"R$ {float(k.revenue):,.0f}")
    b.metric("Total orders", f"{int(k.orders):,}")
    c.metric("Average order value", f"R$ {float(k.revenue) / k.orders:,.2f}")
    d.metric("On-time delivery", f"{float(on_time):.1f}%")

    if st.toggle("Forecast"):
        f = q("SELECT ds, y AS actual, yhat AS predicted FROM forecast_daily ORDER BY ds")
        st.plotly_chart(px.line(f, x="ds", y=["actual", "predicted"],
                                title="Daily revenue: actual and predicted"))
    else:
        m = q("""SELECT DATE_TRUNC('month', full_date) AS month, SUM(revenue) AS revenue
                 FROM v_sales WHERE full_date >= '2017-01-01' AND full_date < '2018-09-01'
                 GROUP BY 1 ORDER BY 1""")
        st.plotly_chart(px.line(m, x="month", y="revenue", title="Monthly revenue"))

    geo = q("""
        WITH sales AS (
          SELECT c.customer_state AS state, SUM(s.revenue) AS revenue
          FROM v_sales s JOIN dim_customers c USING (customer_id) GROUP BY 1),
        centre AS (SELECT state, AVG(lat) AS lat, AVG(lng) AS lng
                   FROM dim_geolocation GROUP BY state)
        SELECT * FROM sales JOIN centre USING (state)""")
    geo[["revenue", "lat", "lng"]] = geo[["revenue", "lat", "lng"]].astype(float)
    fig = px.scatter_geo(geo, lat="lat", lon="lng", size="revenue", hover_name="state",
                         scope="south america", title="Revenue by state")
    st.plotly_chart(fig)

else:
    st.title("Operations and customers")
    r = q("""
        SELECT COUNT(*) FILTER (WHERE n > 1) AS repeaters,
               100.0 * COUNT(*) FILTER (WHERE n > 1) / COUNT(*) AS pct
        FROM (SELECT c.customer_unique_id, COUNT(DISTINCT s.order_id) AS n
              FROM v_sales s JOIN dim_customers c USING (customer_id)
              GROUP BY 1) t""").iloc[0]
    st.metric("Customers with more than 1 order",
              f"{int(r.repeaters):,}", f"{float(r.pct):.1f}% of customers", delta_color="off")

    rv = q("""SELECT review_score, AVG(delivery_time_days) AS avg_days
              FROM fact_order_delivery
              WHERE review_score IS NOT NULL AND delivery_time_days IS NOT NULL
              GROUP BY 1 ORDER BY 1""")
    rv["avg_days"] = rv["avg_days"].astype(float)
    st.plotly_chart(px.bar(rv, x="review_score", y="avg_days",
                           title="Average delivery days for each review score"))

    left, right = st.columns(2)
    left.subheader("Top 10 sellers by revenue")
    left.dataframe(q("""SELECT seller_id, SUM(revenue) AS revenue FROM v_sales
                        GROUP BY 1 ORDER BY 2 DESC LIMIT 10"""))
    right.subheader("Top 10 sellers by speed (20+ orders)")
    right.dataframe(q("""
        SELECT s.seller_id, ROUND(AVG(o.delivery_time_days), 1) AS avg_days,
               COUNT(*) AS orders
        FROM (SELECT DISTINCT seller_id, order_id FROM v_sales) s
        JOIN fact_order_delivery o USING (order_id)
        WHERE o.delivery_time_days IS NOT NULL
        GROUP BY 1 HAVING COUNT(*) >= 20
        ORDER BY 2 LIMIT 10"""))
