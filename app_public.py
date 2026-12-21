import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

st.title("🌙 Zippto Night Owl Analytics")
st.caption("Public dashboard | Aggregated business analytics")


# =====================================
# LOAD AGGREGATED DATA
# =====================================

@st.cache_data
def load_data():

    city_period = pd.read_csv("dashboard_city_period.csv")
    weekly = pd.read_csv("dashboard_weekly.csv")
    experiment = pd.read_csv("dashboard_experiment.csv")
    experiment_weekly = pd.read_csv(
        "dashboard_experiment_weekly.csv"
    )
    city_margin = pd.read_csv(
        "dashboard_city_night_margin.csv"
    )

    weekly["week_start"] = pd.to_datetime(weekly["week_start"])
    experiment_weekly["week_start"] = pd.to_datetime(
        experiment_weekly["week_start"]
    )

    return (
        city_period,
        weekly,
        experiment,
        experiment_weekly,
        city_margin
    )


try:
    (
        city_period,
        weekly,
        experiment,
        experiment_weekly,
        city_margin
    ) = load_data()

except Exception as e:
    st.error(f"Unable to load dashboard data: {e}")
    st.stop()


# =====================================
# FILTERS
# =====================================

st.sidebar.header("Dashboard Filters")

cities = sorted(city_period["city"].unique())

selected_cities = st.sidebar.multiselect(
    "Select Cities",
    cities,
    default=cities
)

period_filter = st.sidebar.selectbox(
    "Select Period",
    ["All", "Night", "Day"]
)

selected_data = city_period[
    city_period["city"].isin(selected_cities)
].copy()

# Keep both periods for comparisons
comparison_data = selected_data.copy()

# Apply period filter to overview and city performance
if period_filter != "All":
    selected_data = selected_data[
        selected_data["period"] == period_filter
    ]


# =====================================
# EXECUTIVE OVERVIEW
# =====================================

st.header("1. Executive Overview")

total_orders = selected_data["orders"].sum()
total_gmv = selected_data["gmv"].sum()

aov = total_gmv / total_orders if total_orders else 0

all_city_orders = comparison_data["orders"].sum()

night_orders = comparison_data.loc[
    comparison_data["period"] == "Night", "orders"
].sum()

night_share = (
    night_orders / all_city_orders * 100
    if all_city_orders else 0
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
    comparison_data.groupby("period")
    .agg(
        orders=("orders", "sum"),
        gmv=("gmv", "sum"),
        on_time_orders=("on_time_orders", "sum")
    )
    .reset_index()
)

period_summary["average_gmv"] = (
    period_summary["gmv"]
    / period_summary["orders"].replace(0, 1)
)

period_summary["on_time_percentage"] = (
    period_summary["on_time_orders"]
    / period_summary["orders"].replace(0, 1) * 100
)

c1, c2 = st.columns(2)

with c1:
    fig = px.bar(
        period_summary,
        x="period",
        y="orders",
        color="period",
        title="Delivered Orders: Night vs Day"
    )
    st.plotly_chart(fig, use_container_width=True)

with c2:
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
    selected_data.groupby("city")
    .agg(
        orders=("orders", "sum"),
        gmv=("gmv", "sum")
    )
    .reset_index()
    .sort_values("gmv", ascending=False)
)

c1, c2 = st.columns(2)

with c1:
    fig = px.bar(
        city_summary,
        x="city",
        y="gmv",
        title="Delivered GMV by City"
    )
    st.plotly_chart(fig, use_container_width=True)

with c2:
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
# WEEKLY NIGHT TRENDS
# =====================================

st.header("4. Weekly Night Order Trends")

weekly_filtered = weekly[
    weekly["city"].isin(selected_cities)
]

weekly_summary = (
    weekly_filtered.groupby("week_start")["night_orders"]
    .sum()
    .reset_index()
)

fig = px.line(
    weekly_summary,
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

st.dataframe(
    experiment,
    use_container_width=True
)

if set(experiment["experiment_group"]) == {
    "control", "free_delivery"
}:

    values = experiment.set_index(
        "experiment_group"
    )["night_orders"] / experiment.set_index(
        "experiment_group"
    )["assigned_users"]

    lift = (
        (values["free_delivery"] - values["control"])
        / values["control"] * 100
    )

    st.metric("Free Delivery Order Lift", f"{lift:.2f}%")


# =====================================
# NOVELTY EFFECT
# =====================================

st.header("6. Novelty Effect Analysis")

novelty_filtered = experiment_weekly.copy()

fig = px.line(
    novelty_filtered,
    x="week_start",
    y=novelty_filtered["night_orders"] /
      novelty_filtered["assigned_users"],
    color="experiment_group",
    markers=True,
    title="Weekly Night Orders per Assigned User",
    labels={
        "week_start": "Week",
        "y": "Orders per Assigned User",
        "experiment_group": "Experiment Group"
    }
)

st.plotly_chart(fig, use_container_width=True)

st.info(
    "The early treatment lift was stronger than the later lift. "
    "This pattern is consistent with a possible novelty effect, "
    "but does not prove one."
)


# =====================================
# CONTRIBUTION MARGIN
# =====================================

st.divider()
st.header("7. Contribution Margin Analysis")

margin_data = city_margin[
    city_margin["city"].isin(selected_cities)
].copy()

fixed_cost = margin_data["fixed_store_cost"].sum()

night_variable = period_summary.loc[
    period_summary["period"] == "Night",
    "orders"
]

night_orders_count = (
    night_variable.iloc[0] if len(night_variable) else 0
)

night_variable_contribution = comparison_data.loc[
    comparison_data["period"] == "Night",
    "variable_contribution"
].sum()

day_variable_contribution = comparison_data.loc[
    comparison_data["period"] == "Day",
    "variable_contribution"
].sum()

day_orders_count = comparison_data.loc[
    comparison_data["period"] == "Day",
    "orders"
].sum()

margin_summary = pd.DataFrame([
    {
        "period": "Night",
        "orders": night_orders_count,
        "fixed_store_cost": fixed_cost,
        "total_contribution": (
            night_variable_contribution - fixed_cost
        )
    },
    {
        "period": "Day",
        "orders": day_orders_count,
        "fixed_store_cost": 0,
        "total_contribution": day_variable_contribution
    }
])

margin_summary["contribution_per_order"] = (
    margin_summary["total_contribution"]
    / margin_summary["orders"].replace(0, 1)
)

st.subheader("Night vs Day Profitability")

st.dataframe(
    margin_summary.round(2),
    use_container_width=True
)

st.subheader("Night Contribution by City")

st.dataframe(
    margin_data.round(2),
    use_container_width=True
)

fig = px.bar(
    margin_data,
    x="city",
    y="contribution_per_order",
    color="contribution_per_order",
    title="Night Contribution Margin per Order by City"
)

st.plotly_chart(fig, use_container_width=True)

st.info(
    "Fixed night-store costs are allocated across all "
    "night-enabled stores for every calendar night since launch."
)

st.caption(
    "Source: Aggregated Zippto project data. "
    "No individual customer or order identifiers are used."
)

st.success("Public dashboard loaded successfully!")