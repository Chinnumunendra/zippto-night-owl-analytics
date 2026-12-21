
import streamlit as st
import pandas as pd
import plotly.express as px

# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

st.title("🌙 Zippto Night Owl Analytics")
st.caption("Business performance | Night vs Day | Experiment analysis")

# =====================================
# LOAD DATA
# =====================================

@st.cache_data
def load_data():

    orders = pd.read_csv("cleaned_orders.csv")
    delivered = pd.read_csv("delivered_orders.csv")
    experiment = pd.read_csv("experiment_assignment.csv")

    stores = pd.read_csv("stores.csv")
    rider_cost = pd.read_csv("cost_rider_by_hour.csv", nrows=24)
    orders["created_at"] = pd.to_datetime(
        orders["created_at"], utc=True
    ).dt.tz_convert("Asia/Kolkata")

    delivered["created_at"] = pd.to_datetime(
        delivered["created_at"], utc=True
    ).dt.tz_convert("Asia/Kolkata")

    orders["hour"] = orders["created_at"].dt.hour
    delivered["hour"] = delivered["created_at"].dt.hour

    orders["period"] = orders["hour"].apply(
        lambda h: "Night" if h < 4 else "Day"
    )

    delivered["period"] = delivered["hour"].apply(
        lambda h: "Night" if h < 4 else "Day"
    )

    return orders, delivered, experiment, stores, rider_cost


try:
    orders, delivered, experiment, stores, rider_cost = load_data()
except Exception as e:
    st.error(f"Unable to load data: {e}")
    st.stop()

# =====================================
# LAUNCH DATE FILTER
# =====================================

launch_date = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

orders = orders[
    orders["created_at"] >= launch_date
].copy()

delivered = delivered[
    delivered["created_at"] >= launch_date
].copy()

# =====================================
# SIDEBAR FILTERS
# =====================================

st.sidebar.header("Dashboard Filters")

cities = sorted(delivered["city"].dropna().unique())

selected_cities = st.sidebar.multiselect(
    "Select Cities",
    cities,
    default=cities
)

period_filter = st.sidebar.selectbox(
    "Select Period",
    ["All", "Night", "Day"]
)

filtered = delivered[
    delivered["city"].isin(selected_cities)
].copy()

if period_filter != "All":
    filtered = filtered[
        filtered["period"] == period_filter
    ]

# =====================================
# EXECUTIVE OVERVIEW
# =====================================

st.header("1. Executive Overview")

total_orders = len(filtered)

total_gmv = filtered["gmv"].sum()

aov = (
    total_gmv / total_orders
    if total_orders > 0 else 0
)

night_orders = len(
    filtered[filtered["period"] == "Night"]
)

night_share = (
    night_orders / total_orders * 100
    if total_orders > 0 else 0
)

c1, c2, c3, c4 = st.columns(4)

c1.metric("Delivered Orders", f"{total_orders:,}")
c2.metric("Delivered GMV", f"₹{total_gmv:,.0f}")
c3.metric("Average Order Value", f"₹{aov:,.2f}")
c4.metric("Night Order Share", f"{night_share:.2f}%")

st.divider()

# =====================================
# NIGHT VS DAY
# =====================================

st.header("2. Night vs Day Performance")

period_summary = (
    filtered.groupby("period")
    .agg(
        orders=("order_id", "nunique"),
        gmv=("gmv", "sum"),
        average_gmv=("gmv", "mean"),
        on_time=("delivered_minutes",
                 lambda x: (
                     x <= filtered.loc[x.index, "promised_minutes"]
                 ).mean() * 100)
    )
    .reset_index()
)

col1, col2 = st.columns(2)

with col1:
    fig = px.bar(
        period_summary,
        x="period",
        y="orders",
        color="period",
        title="Delivered Orders: Night vs Day"
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = px.bar(
        period_summary,
        x="period",
        y="average_gmv",
        color="period",
        title="Average Order Value"
    )
    st.plotly_chart(fig, use_container_width=True)

st.dataframe(period_summary, use_container_width=True)

st.divider()

# =====================================
# CITY PERFORMANCE
# =====================================

st.header("3. City Performance")

city_summary = (
    filtered.groupby("city")
    .agg(
        orders=("order_id", "nunique"),
        gmv=("gmv", "sum"),
        average_gmv=("gmv", "mean")
    )
    .reset_index()
    .sort_values("gmv", ascending=False)
)

col1, col2 = st.columns(2)

with col1:
    fig = px.bar(
        city_summary,
        x="city",
        y="gmv",
        title="Delivered GMV by City",
        text_auto=".2s"
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = px.pie(
        city_summary,
        names="city",
        values="orders",
        title="Order Share by City"
    )
    st.plotly_chart(fig, use_container_width=True)

st.dataframe(city_summary, use_container_width=True)

st.divider()

# =====================================
# WEEKLY TRENDS
# =====================================

st.header("4. Weekly Night Order Trends")

night_data = filtered[
    filtered["period"] == "Night"
].copy()

night_data["week_start"] = (
    night_data["created_at"].dt.normalize()
    - pd.to_timedelta(
        night_data["created_at"].dt.dayofweek,
        unit="D"
    )
)

weekly = (
    night_data.groupby("week_start")["order_id"]
    .nunique()
    .reset_index(name="night_orders")
)

fig = px.line(
    weekly,
    x="week_start",
    y="night_orders",
    markers=True,
    title="Weekly Night Orders"
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

# =====================================
# EXPERIMENT RESULTS
# =====================================

st.header("5. Free Delivery Experiment")

experiment_orders = night_data.merge(
    experiment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

experiment_summary = (
    experiment_orders.groupby("experiment_group")
    .agg(
        night_orders=("order_id", "nunique"),
        customers=("customer_id", "nunique")
    )
    .reset_index()
)

assigned_users = experiment.groupby(
    "experiment_group"
)["customer_id"].nunique()

experiment_summary["assigned_users"] = (
    experiment_summary["experiment_group"].map(assigned_users)
)

experiment_summary["orders_per_user"] = (
    experiment_summary["night_orders"]
    / experiment_summary["assigned_users"]
)

st.dataframe(
    experiment_summary,
    use_container_width=True
)

if set(experiment_summary["experiment_group"]) == {
    "control", "free_delivery"
}:
    values = experiment_summary.set_index(
        "experiment_group"
    )["orders_per_user"]

    lift = (
        (values["free_delivery"] - values["control"])
        / values["control"] * 100
    )

    st.metric("Free Delivery Order Lift", f"{lift:.2f}%")

# =====================================
# NOVELTY EFFECT ANALYSIS
# =====================================

st.header("6. Novelty Effect Analysis")

# Use all delivered night orders since launch
novelty_data = delivered[
    (delivered["period"] == "Night")
].copy()

# Merge experiment assignments
novelty_data = novelty_data.merge(
    experiment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

# Calculate week start (Monday)
novelty_data["week_start"] = (
    novelty_data["created_at"].dt.normalize()
    - pd.to_timedelta(
        novelty_data["created_at"].dt.dayofweek,
        unit="D"
    )
)

# Count assigned users in each group
group_sizes = (
    experiment.groupby("experiment_group")["customer_id"]
    .nunique()
)

# Count weekly orders
weekly_experiment = (
    novelty_data.groupby(
        ["week_start", "experiment_group"]
    )["order_id"]
    .nunique()
    .reset_index(name="night_orders")
)

weekly_experiment["assigned_users"] = (
    weekly_experiment["experiment_group"].map(group_sizes)
)

# Orders per assigned user
weekly_experiment["orders_per_user"] = (
    weekly_experiment["night_orders"]
    / weekly_experiment["assigned_users"]
)

# Plot weekly trend
fig = px.line(
    weekly_experiment,
    x="week_start",
    y="orders_per_user",
    color="experiment_group",
    markers=True,
    title="Weekly Night Orders per Assigned User",
    labels={
        "week_start": "Week",
        "orders_per_user": "Night Orders per Assigned User",
        "experiment_group": "Experiment Group"
    }
)

st.plotly_chart(fig, use_container_width=True)

st.info(
    "The early treatment lift was stronger than the later lift. "
    "This pattern is consistent with a possible novelty effect, "
    "but does not prove one."
)


st.caption(
    "Source: Zippto project dataset. "
    "Night period is defined as 00:00–03:59 IST."
)

st.success("Dashboard loaded successfully!")
