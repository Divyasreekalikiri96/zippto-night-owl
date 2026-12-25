
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(
    page_title="Zippto Night Owl Dashboard",
    page_icon="🌙",
    layout="wide"
)
st.markdown("""
<style>
/* Main dashboard background */
.stApp {
    background: linear-gradient(135deg, #0B1220, #111827);
    color: #F8FAFC;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #111827;
}

/* KPI metric cards */
[data-testid="stMetric"] {
    background: #17243A;
    border: 1px solid #334155;
    padding: 18px;
    border-radius: 14px;
}

/* Headings */
h1, h2, h3 {
    color: #F8FAFC !important;
}

/* Paragraphs and labels */
p, label, [data-testid="stMetricLabel"] {
    color: #CBD5E1;
}

/* Chart and content containers */
[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 14px;
}

/* Accent colour */
.stButton button {
    background-color: #8B5CF6;
    color: white;
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    orders = pd.read_csv("dashboard_orders.csv")
    refunds = pd.read_csv("dashboard_refunds.csv")
    stores = pd.read_csv("dashboard_stores.csv")
    rider_cost = pd.read_csv("dashboard_rider_cost.csv")
    experiment = pd.read_csv("dashboard_experiment.csv")

    orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])
    orders["order_date"] = pd.to_datetime(orders["order_date"]).dt.date

    return orders, refunds, stores, rider_cost, experiment

dashboard_orders, refunds, stores, rider_cost, experiment = load_data()

st.title("🌙 Zippto Night Owl")
st.markdown("""
<div style="
    height: 4px;
    width: 110px;
    background: linear-gradient(90deg, #8B5CF6, #C084FC);
    border-radius: 10px;
    margin-top: -10px;
    margin-bottom: 18px;
"></div>
""", unsafe_allow_html=True)
st.subheader("Are late-night orders making or losing money?")
st.caption("Business Performance Dashboard | 28 Sep – 22 Nov 2026")

# Sidebar filters
st.sidebar.header("Dashboard Filters")

city_options = sorted(dashboard_orders["city"].dropna().unique())

selected_cities = st.sidebar.multiselect(
    "Select City",
    options=city_options,
    default=city_options
)

min_date = dashboard_orders["order_date"].min()
max_date = dashboard_orders["order_date"].max()

selected_dates = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

selected_period = st.sidebar.selectbox(
    "Select Period",
    ["All", "Night", "Day"]
)

# Apply filters
filtered_orders = dashboard_orders[
    dashboard_orders["city"].isin(selected_cities)
].copy()

if len(selected_dates) == 2:
    start_date, end_date = selected_dates

    filtered_orders = filtered_orders[
        (filtered_orders["order_date"] >= start_date) &
        (filtered_orders["order_date"] <= end_date)
    ]

if selected_period != "All":
    filtered_orders = filtered_orders[
        filtered_orders["period"] == selected_period
    ]

# KPI cards
st.header("Overall Order Performance")

col1, col2, col3 = st.columns(3)

col1.metric("Delivered Orders", f"{len(filtered_orders):,}")

night_orders = filtered_orders[
    filtered_orders["period"] == "Night"
]

day_orders = filtered_orders[
    filtered_orders["period"] == "Day"
]

col2.metric("Night Orders", f"{len(night_orders):,}")

night_share = (
    len(night_orders) / len(filtered_orders) * 100
    if len(filtered_orders) > 0 else 0
)

col3.metric("Night Order Share", f"{night_share:.2f}%")
# Night Customer Repeat Rate

st.header("Night Customer Repeat Rate")

night_customer_orders = filtered_orders[
    filtered_orders["period"] == "Night"
]

customer_night_counts = (
    night_customer_orders.groupby("customer_id")["order_id"]
    .count()
)

total_night_customers = len(customer_night_counts)

repeat_night_customers = (
    customer_night_counts >= 2
).sum()

night_repeat_rate = (
    repeat_night_customers / total_night_customers * 100
    if total_night_customers > 0 else 0
)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Night Customers",
    f"{total_night_customers:,}"
)

col2.metric(
    "Repeat Night Customers",
    f"{repeat_night_customers:,}"
)

col3.metric(
    "Night Repeat Rate",
    f"{night_repeat_rate:.2f}%"
)
# Night vs Day chart
st.header("Night vs Day Order Comparison")

period_summary = (
    filtered_orders.groupby("period")
    .size()
    .reset_index(name="Total Orders")
)

fig = px.bar(
    period_summary,
    x="period",
    y="Total Orders",
    color="period",
    text="Total Orders",
    title="Delivered Orders: Night vs Day",
    labels={
        "period": "Order Period",
        "Total Orders": "Number of Orders"
    }
)

fig.update_traces(textposition="outside")
fig.update_layout(showlegend=False)

st.plotly_chart(fig, use_container_width=True)

# Average Order Value comparison

st.header("Average Order Value: Night vs Day")

aov_summary = (
    filtered_orders.groupby("period")
    .agg(
        Total_Orders=("order_id", "count"),
        Total_GMV=("gmv", "sum")
    )
    .reset_index()
)

aov_summary["AOV"] = (
    aov_summary["Total_GMV"] /
    aov_summary["Total_Orders"]
)

fig_aov = px.bar(
    aov_summary,
    x="period",
    y="AOV",
    color="period",
    text="AOV",
    title="Average Order Value (₹): Night vs Day",
    labels={
        "period": "Order Period",
        "AOV": "Average Order Value (₹)"
    }
)

fig_aov.update_traces(
    texttemplate="₹%{text:.2f}",
    textposition="outside"
)

fig_aov.update_layout(showlegend=False)

st.plotly_chart(fig_aov, use_container_width=True)

# On-Time Delivery Performance

st.header("On-Time Delivery: Night vs Day")

filtered_orders["is_on_time"] = (
    filtered_orders["delivered_minutes"] <=
    filtered_orders["promised_minutes"]
)

ontime_summary = (
    filtered_orders.groupby("period")
    .agg(
        Total_Orders=("order_id", "count"),
        On_Time_Orders=("is_on_time", "sum")
    )
    .reset_index()
)

ontime_summary["On_Time_Percentage"] = (
    ontime_summary["On_Time_Orders"] /
    ontime_summary["Total_Orders"] * 100
)

fig_ontime = px.bar(
    ontime_summary,
    x="period",
    y="On_Time_Percentage",
    color="period",
    text="On_Time_Percentage",
    title="On-Time Delivery Percentage: Night vs Day",
    labels={
        "period": "Order Period",
        "On_Time_Percentage": "On-Time Delivery (%)"
    }
)

fig_ontime.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside"
)

fig_ontime.update_layout(showlegend=False)

st.plotly_chart(fig_ontime, use_container_width=True)

# City-wise Night Order Comparison

st.header("City-wise Night Order Performance")

city_night_summary = (
    filtered_orders[filtered_orders["period"] == "Night"]
    .groupby("city")
    .size()
    .reset_index(name="Night Orders")
    .sort_values("Night Orders", ascending=False)
)

fig_city = px.bar(
    city_night_summary,
    x="city",
    y="Night Orders",
    color="city",
    text="Night Orders",
    title="Night Orders by City",
    labels={
        "city": "City",
        "Night Orders": "Number of Night Orders"
    }
)

fig_city.update_traces(textposition="outside")
fig_city.update_layout(showlegend=False)

st.plotly_chart(fig_city, use_container_width=True)

# City-wise Net GMV

st.header("City-wise Net GMV")

# Calculate delivered GMV for selected cities and dates
city_gmv = (
    filtered_orders.groupby("city")["gmv"]
    .sum()
    .reset_index(name="Delivered GMV")
)

# Link refunds to original orders
refunds_copy = refunds.copy()

refunds_copy["original_order_id"] = (
    refunds_copy["order_id"].astype(str).str.replace(
        r"-R$", "", regex=True
    )
)
# City-wise Net GMV

st.header("City-wise Net GMV")

# Calculate delivered GMV
city_gmv = (
    filtered_orders.groupby("city")["gmv"]
    .sum()
    .reset_index(name="Delivered GMV")
)

# Prepare refund data
refunds_copy = refunds.copy()

refunds_copy["original_order_id"] = (
    refunds_copy["order_id"].astype(str).str.replace(
        r"-R$", "", regex=True
    )
)

# Keep only necessary refund columns
refunds_copy = refunds_copy[
    ["original_order_id", "gmv"]
]

# Match refunds with filtered original orders
refund_links = refunds_copy.merge(
    filtered_orders[["order_id", "city"]],
    left_on="original_order_id",
    right_on="order_id",
    how="inner"
)

# Calculate refunded GMV by city
city_refunds = (
    refund_links.groupby("city")["gmv"]
    .sum()
    .abs()
    .reset_index(name="Refunded GMV")
)

# Calculate net GMV
city_net_gmv = city_gmv.merge(
    city_refunds,
    on="city",
    how="left"
)

city_net_gmv["Refunded GMV"] = (
    city_net_gmv["Refunded GMV"].fillna(0)
)

city_net_gmv["Net GMV"] = (
    city_net_gmv["Delivered GMV"] -
    city_net_gmv["Refunded GMV"]
)

# Create chart
fig_net_gmv = px.bar(
    city_net_gmv.sort_values(
        "Net GMV", ascending=False
    ),
    x="city",
    y="Net GMV",
    color="city",
    text="Net GMV",
    title="Net GMV by City (₹)",
    labels={
        "city": "City",
        "Net GMV": "Net GMV (₹)"
    }
)

fig_net_gmv.update_traces(
    texttemplate="₹%{text:,.0f}",
    textposition="outside"
)

fig_net_gmv.update_layout(showlegend=False)

st.plotly_chart(
    fig_net_gmv,
    use_container_width=True
)

# Refund Rate: Night vs Day

st.header("Refund Rate: Night vs Day")

# Match refunds to original orders
refunds_for_rate = refunds.copy()

refunds_for_rate["original_order_id"] = (
    refunds_for_rate["order_id"].astype(str).str.replace(
        r"-R$", "", regex=True
    )
)

# Keep necessary refund columns
refunds_for_rate = refunds_for_rate[
    ["original_order_id", "gmv"]
]

# Match refunds with filtered orders
refund_rate_data = refunds_for_rate.merge(
    filtered_orders[["order_id", "period"]],
    left_on="original_order_id",
    right_on="order_id",
    how="inner"
)

# Calculate refunded GMV
refund_summary = (
    refund_rate_data.groupby("period")["gmv"]
    .sum()
    .abs()
    .reset_index(name="Refunded GMV")
)

# Calculate delivered GMV
delivered_summary = (
    filtered_orders.groupby("period")["gmv"]
    .sum()
    .reset_index(name="Delivered GMV")
)

# Combine both summaries
refund_summary = refund_summary.merge(
    delivered_summary,
    on="period",
    how="right"
)

refund_summary["Refunded GMV"] = (
    refund_summary["Refunded GMV"].fillna(0)
)

refund_summary["Refund Rate"] = (
    refund_summary["Refunded GMV"] /
    refund_summary["Delivered GMV"] * 100
)

# Create chart
fig_refund = px.bar(
    refund_summary,
    x="period",
    y="Refund Rate",
    color="period",
    text="Refund Rate",
    title="Refund Rate: Night vs Day",
    labels={
        "period": "Order Period",
        "Refund Rate": "Refunded GMV (%)"
    }
)

fig_refund.update_traces(
    texttemplate="%{text:.2f}%",
    textposition="outside"
)

fig_refund.update_layout(showlegend=False)

st.plotly_chart(
    fig_refund,
    use_container_width=True
)

# Contribution Margin: Night vs Day

st.header("Contribution Margin per Order: Night vs Day")

# Prepare order-level contribution margin data
cm_orders = filtered_orders.copy()

# Get rider cost for each order's hour
rider_cost_map = rider_cost.set_index("hour")["rider_cost_per_order"]

cm_orders["rider_cost"] = cm_orders["order_hour"].map(rider_cost_map)

# Calculate net revenue
cm_orders["net_revenue"] = (
    0.22 * (cm_orders["gmv"] - cm_orders["discount"])
    + cm_orders["delivery_fee"]
)

# Calculate variable costs
cm_orders["variable_costs"] = (
    cm_orders["rider_cost"] + 7
)

# Summarize by Night and Day
cm_summary = (
    cm_orders.groupby("period")
    .agg(
        Total_Orders=("order_id", "count"),
        Net_Revenue=("net_revenue", "sum"),
        Variable_Costs=("variable_costs", "sum")
    )
    .reset_index()
)

# Calculate fixed night-store cost for selected cities and dates
night_enabled_stores = stores[
    (stores["city"].isin(selected_cities))
    & (stores["night_enabled"] == True)
]

number_of_nights = (selected_dates[1] - selected_dates[0]).days + 1

total_night_store_cost = (
    len(night_enabled_stores) * 2300 * number_of_nights
)

# Apply fixed store cost only to Night
cm_summary["Night_Store_Cost"] = 0.0

if "Night" in cm_summary["period"].values:
    cm_summary.loc[
        cm_summary["period"] == "Night",
        "Night_Store_Cost"
    ] = total_night_store_cost

# Calculate total contribution margin
cm_summary["Total_CM"] = (
    cm_summary["Net_Revenue"]
    - cm_summary["Variable_Costs"]
    - cm_summary["Night_Store_Cost"]
)

# Calculate contribution margin per order
cm_summary["CM_Per_Order"] = (
    cm_summary["Total_CM"] / cm_summary["Total_Orders"]
)

# Display summary
st.dataframe(
    cm_summary[
        [
            "period",
            "Total_Orders",
            "Net_Revenue",
            "Variable_Costs",
            "Night_Store_Cost",
            "Total_CM",
            "CM_Per_Order"
        ]
    ].round(2),
    use_container_width=True
)

# Create chart
fig_cm = px.bar(
    cm_summary,
    x="period",
    y="CM_Per_Order",
    color="period",
    text="CM_Per_Order",
    title="Contribution Margin per Order (₹): Night vs Day",
    labels={
        "period": "Order Period",
        "CM_Per_Order": "Contribution Margin per Order (₹)"
    }
)

fig_cm.update_traces(
    texttemplate="₹%{text:.2f}",
    textposition="outside"
)

fig_cm.add_hline(y=0, line_dash="dash")

fig_cm.update_layout(showlegend=False)

st.plotly_chart(
    fig_cm,
    use_container_width=True
)

# City-wise Night Contribution Margin

st.header("City-wise Night Contribution Margin per Order")

# Keep only night orders
city_cm_orders = filtered_orders[
    filtered_orders["period"] == "Night"
].copy()

# Calculate rider cost
city_cm_orders["rider_cost"] = (
    city_cm_orders["order_hour"].map(
        rider_cost.set_index("hour")["rider_cost_per_order"]
    )
)

# Calculate net revenue
city_cm_orders["net_revenue"] = (
    0.22 * (city_cm_orders["gmv"] - city_cm_orders["discount"])
    + city_cm_orders["delivery_fee"]
)

# Calculate variable costs
city_cm_orders["variable_costs"] = (
    city_cm_orders["rider_cost"] + 7
)

# Summarize by city
city_cm_summary = (
    city_cm_orders.groupby("city")
    .agg(
        Night_Orders=("order_id", "count"),
        Net_Revenue=("net_revenue", "sum"),
        Variable_Costs=("variable_costs", "sum")
    )
    .reset_index()
)

# Calculate fixed cost for each city's night-enabled stores
city_store_cost = (
    stores[stores["night_enabled"] == True]
    .groupby("city")
    .size()
    .reset_index(name="Night_Enabled_Stores")
)

city_cm_summary = city_cm_summary.merge(
    city_store_cost,
    on="city",
    how="left"
)

city_cm_summary["Night_Enabled_Stores"] = (
    city_cm_summary["Night_Enabled_Stores"].fillna(0)
)

city_cm_summary["Night_Store_Cost"] = (
    city_cm_summary["Night_Enabled_Stores"]
    * 2300
    * number_of_nights
)

# Calculate contribution margin
city_cm_summary["Total_CM"] = (
    city_cm_summary["Net_Revenue"]
    - city_cm_summary["Variable_Costs"]
    - city_cm_summary["Night_Store_Cost"]
)

city_cm_summary["CM_Per_Order"] = (
    city_cm_summary["Total_CM"]
    / city_cm_summary["Night_Orders"]
)

# Sort from worst to best
city_cm_summary = city_cm_summary.sort_values(
    "CM_Per_Order"
)

# Display table
st.dataframe(
    city_cm_summary[
        [
            "city",
            "Night_Orders",
            "Night_Store_Cost",
            "Total_CM",
            "CM_Per_Order"
        ]
    ].round(2),
    use_container_width=True
)

# Create chart
fig_city_cm = px.bar(
    city_cm_summary,
    x="city",
    y="CM_Per_Order",
    color="city",
    text="CM_Per_Order",
    title="Night Contribution Margin per Order by City",
    labels={
        "city": "City",
        "CM_Per_Order": "Contribution Margin per Order (₹)"
    }
)

fig_city_cm.update_traces(
    texttemplate="₹%{text:.2f}",
    textposition="outside"
)

fig_city_cm.add_hline(y=0, line_dash="dash")
fig_city_cm.update_layout(showlegend=False)

st.plotly_chart(
    fig_city_cm,
    use_container_width=True
)

# Free Delivery Experiment Analysis

st.header("Free Delivery Experiment: Night Orders per User")

# Keep customers assigned to the experiment
experiment_data = experiment.copy()

# Count night orders for each customer
night_order_counts = (
    dashboard_orders[dashboard_orders["period"] == "Night"]
    .groupby("customer_id")
    .size()
    .reset_index(name="Night_Orders")
)

# Include customers with zero night orders
experiment_data = experiment_data.merge(
    night_order_counts,
    on="customer_id",
    how="left"
)

experiment_data["Night_Orders"] = (
    experiment_data["Night_Orders"].fillna(0)
)

# Calculate group performance
experiment_summary = (
    experiment_data.groupby("experiment_group")
    .agg(
        Assigned_Customers=("customer_id", "nunique"),
        Total_Night_Orders=("Night_Orders", "sum")
    )
    .reset_index()
)

experiment_summary["Avg_Night_Orders_Per_User"] = (
    experiment_summary["Total_Night_Orders"]
    / experiment_summary["Assigned_Customers"]
)

# Calculate percentage lift
group_averages = experiment_summary.set_index(
    "experiment_group"
)["Avg_Night_Orders_Per_User"]

if "free_delivery" in group_averages.index and "control" in group_averages.index:
    control_average = group_averages["control"]
    free_delivery_average = group_averages["free_delivery"]

    lift = (
        (free_delivery_average - control_average)
        / control_average * 100
        if control_average > 0 else 0
    )
else:
    lift = 0

# Display results
st.dataframe(
    experiment_summary.round(4),
    use_container_width=True
)

st.metric("Free Delivery Lift in Night Orders", f"{lift:.2f}%")

# Create chart
fig_experiment = px.bar(
    experiment_summary,
    x="experiment_group",
    y="Avg_Night_Orders_Per_User",
    color="experiment_group",
    text="Avg_Night_Orders_Per_User",
    title="Average Night Orders per Assigned User",
    labels={
        "experiment_group": "Experiment Group",
        "Avg_Night_Orders_Per_User": "Night Orders per User"
    }
)

fig_experiment.update_traces(
    texttemplate="%{text:.4f}",
    textposition="outside"
)

fig_experiment.update_layout(showlegend=False)

st.plotly_chart(
    fig_experiment,
    use_container_width=True
)

st.success("Dashboard loaded successfully!")
