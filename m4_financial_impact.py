
import pandas as pd

# ==========================================
# 1. LOAD DATA
# ==========================================

experiment = pd.read_csv("experiment_assignment.csv")
orders = pd.read_csv("delivered_orders.csv")
stores = pd.read_csv("stores.csv")

rider_cost = pd.read_csv(
    "cost_rider_by_hour.csv",
    nrows=24
)

cost_sheet = pd.read_json("cost_sheet.json", typ="series")

# Convert timestamps
orders["created_at"] = pd.to_datetime(
    orders["created_at"], utc=True
).dt.tz_convert("Asia/Kolkata")

launch = pd.Timestamp(
    "2026-09-28 00:00:00",
    tz="Asia/Kolkata"
)

orders = orders[
    (orders["created_at"] >= launch)
    & (orders["created_at"].dt.hour < 4)
].copy()

# ==========================================
# 2. JOIN EXPERIMENT GROUP
# ==========================================

data = orders.merge(
    experiment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner",
    validate="many_to_one"
)

# ==========================================
# 3. ADD OPERATING COSTS
# ==========================================

data["hour"] = data["created_at"].dt.hour

data = data.merge(
    rider_cost[["hour", "rider_cost_per_order"]],
    on="hour",
    how="left"
)

print("Rider cost columns:", rider_cost.columns.tolist())

# Rename cost column if necessary
if "rider_cost_per_order" not in data.columns:
    print("Check the rider cost column name in the CSV.")
    raise SystemExit

data["packaging_cost"] = 7.0

# Revenue before operating costs
data["net_revenue"] = (
    0.22 * (data["gmv"] - data["discount"])
    + data["delivery_fee"]
)

data["variable_cost"] = (
    data["rider_cost_per_order"]
    + data["packaging_cost"]
)

data["variable_contribution"] = (
    data["net_revenue"] - data["variable_cost"]
)

# ==========================================
# 4. GROUP SUMMARY
# ==========================================

summary = data.groupby("experiment_group").agg(
    night_orders=("order_id", "nunique"),
    total_gmv=("gmv", "sum"),
    total_discount=("discount", "sum"),
    total_delivery_fee=("delivery_fee", "sum"),
    total_revenue=("net_revenue", "sum"),
    rider_cost=("rider_cost_per_order", "sum"),
    packaging_cost=("packaging_cost", "sum"),
    variable_contribution=("variable_contribution", "sum")
)

summary["aov"] = summary["total_gmv"] / summary["night_orders"]

summary["contribution_per_order"] = (
    summary["variable_contribution"] / summary["night_orders"]
)

# Include all assigned users, including zero-order users
summary["assigned_users"] = experiment.groupby(
    "experiment_group"
)["customer_id"].nunique()

summary["contribution_per_assigned_user"] = (
    summary["variable_contribution"] / summary["assigned_users"]
)

print("\n========== M4 FINANCIAL COMPARISON ==========")
print(summary.round(2).to_string())

# ==========================================
# 5. STORE COST CONTEXT
# ==========================================

night_enabled_stores = stores[
    stores["night_enabled"].astype(str).str.lower().isin(
        ["true", "1"]
    )
]

night_dates = orders["created_at"].dt.date.nunique()

fixed_store_cost = (
    len(night_enabled_stores)
    * night_dates
    * float(cost_sheet["night_store_cost_per_store_per_night_inr"])
)

print("\n========== FIXED NIGHT STORE COST ==========")
print("Night-enabled stores:", len(night_enabled_stores))
print("Night dates:", night_dates)
print("Total fixed store cost:", round(fixed_store_cost, 2))

print("\nFINANCIAL ANALYSIS COMPLETED")
