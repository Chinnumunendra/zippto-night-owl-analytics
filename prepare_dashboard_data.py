
import pandas as pd
import json
from pathlib import Path

# Load original project data locally
delivered = pd.read_csv("delivered_orders.csv")
experiment = pd.read_csv("experiment_assignment.csv")
stores = pd.read_csv("stores.csv")
rider_cost = pd.read_csv("cost_rider_by_hour.csv", nrows=24)

with open("cost_sheet.json", "r") as f:
    costs = json.load(f)

# Convert timestamps to IST
delivered["created_at"] = pd.to_datetime(
    delivered["created_at"], utc=True
).dt.tz_convert("Asia/Kolkata")

# Keep orders since launch
launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")
delivered = delivered[
    delivered["created_at"] >= launch
].copy()

# Define Night and Day
delivered["hour"] = delivered["created_at"].dt.hour
delivered["period"] = delivered["hour"].apply(
    lambda h: "Night" if h < 4 else "Day"
)

# Weekly grouping
delivered["week_start"] = (
    delivered["created_at"].dt.normalize()
    - pd.to_timedelta(
        delivered["created_at"].dt.dayofweek,
        unit="D"
    )
)

# Add costs
delivered = delivered.merge(
    rider_cost[["hour", "rider_cost_per_order"]],
    on="hour",
    how="left"
)

delivered["net_revenue"] = (
    costs["gross_margin_on_goods"]
    * (delivered["gmv"] - delivered["discount"])
    + delivered["delivery_fee"]
)

delivered["rider_cost"] = delivered["rider_cost_per_order"]
delivered["packaging_cost"] = costs["packaging_cost_per_order"]

delivered["variable_contribution"] = (
    delivered["net_revenue"]
    - delivered["rider_cost"]
    - delivered["packaging_cost"]
)

# 1. City and period summary
city_period = (
    delivered.groupby(["city", "period"])
    .agg(
        orders=("order_id", "nunique"),
        gmv=("gmv", "sum"),
        on_time_orders=(
            "delivered_minutes",
            lambda x: (
                x <= delivered.loc[x.index, "promised_minutes"]
            ).sum()
        ),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        variable_contribution=("variable_contribution", "sum")
    )
    .reset_index()
)

city_period.to_csv("dashboard_city_period.csv", index=False)

# 2. Weekly night orders by city
weekly = (
    delivered[delivered["period"] == "Night"]
    .groupby(["city", "week_start"])["order_id"]
    .nunique()
    .reset_index(name="night_orders")
)

weekly.to_csv("dashboard_weekly.csv", index=False)

# 3. Experiment summaries
night = delivered[delivered["period"] == "Night"].copy()

experiment_summary = (
    night.merge(
        experiment[["customer_id", "experiment_group"]],
        on="customer_id",
        how="inner"
    )
    .groupby("experiment_group")["order_id"]
    .nunique()
    .reset_index(name="night_orders")
)

group_sizes = (
    experiment.groupby("experiment_group")["customer_id"]
    .nunique()
    .rename("assigned_users")
    .reset_index()
)

experiment_summary = experiment_summary.merge(
    group_sizes, on="experiment_group"
)

experiment_summary.to_csv(
    "dashboard_experiment.csv", index=False
)

# 4. Weekly experiment results
weekly_experiment = (
    night.merge(
        experiment[["customer_id", "experiment_group"]],
        on="customer_id",
        how="inner"
    )
    .groupby(["week_start", "experiment_group"])["order_id"]
    .nunique()
    .reset_index(name="night_orders")
)

weekly_experiment = weekly_experiment.merge(
    group_sizes, on="experiment_group"
)

weekly_experiment.to_csv(
    "dashboard_experiment_weekly.csv", index=False
)

# 5. Fixed night-store costs by city
number_of_nights = (
    delivered["created_at"].max().date() - launch.date()
).days + 1

night_stores = stores[stores["night_enabled"] == True]

fixed_cost = (
    night_stores.groupby("city")["store_id"]
    .nunique()
    .mul(
        number_of_nights
        * costs["night_store_cost_per_store_per_night_inr"]
    )
)

city_night = (
    city_period[city_period["period"] == "Night"]
    [[
        "city", "orders", "variable_contribution"
    ]]
    .copy()
)

city_night["fixed_store_cost"] = (
    city_night["city"].map(fixed_cost).fillna(0)
)

city_night["total_contribution"] = (
    city_night["variable_contribution"]
    - city_night["fixed_store_cost"]
)

city_night["contribution_per_order"] = (
    city_night["total_contribution"]
    / city_night["orders"].replace(0, 1)
)

city_night.to_csv(
    "dashboard_city_night_margin.csv", index=False
)

print("DASHBOARD AGGREGATION COMPLETED")
print("Created 5 aggregate dashboard files.")
print("No customer IDs or individual order IDs are exported.")
