from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


st.set_page_config(page_title="SupplyFlow Analytics", layout="wide")

DATA = Path(__file__).resolve().parents[1] / "exports" / "gold_supply_kpis.csv"
kpis = pd.read_csv(DATA)


def metric_value(name):
    return kpis.loc[kpis["metric"].eq(name), "value"].iloc[0]


st.title("SupplyFlow Analytics")

late_rate, lead_time = st.columns(2)
late_rate.metric("Late delivery rate", f"{metric_value('late_delivery_rate'):.2f}%")
lead_time.metric("Average lead time", f"{metric_value('average_lead_time_days'):.2f} days")

orders = kpis[kpis["metric"].eq("orders_by_status")]
stock = kpis[kpis["metric"].eq("low_stock_products")]
suppliers = kpis[kpis["metric"].eq("supplier_delay_days")]

left, right = st.columns(2)

with left:
    st.subheader("Orders by status")
    st.plotly_chart(px.bar(orders, x="dimension_value", y="value", labels={"dimension_value": "Status", "value": "Orders"}), width="stretch")

    st.subheader("Low stock products")
    st.dataframe(stock.rename(columns={"dimension_value": "product", "value": "available_quantity"})[["product", "available_quantity"]], hide_index=True)

with right:
    st.subheader("Supplier delay days")
    st.plotly_chart(px.bar(suppliers.sort_values("value", ascending=False), x="value", y="dimension_value", orientation="h", labels={"dimension_value": "Supplier", "value": "Delay days"}), width="stretch")
