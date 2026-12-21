
import pandas as pd

# Load data
experiment = pd.read_csv("experiment_assignment.csv")
orders = pd.read_csv("delivered_orders.csv")

# Convert timestamps to IST
orders["created_at"] = pd.to_datetime(
    orders["created_at"], utc=True
).dt.tz_convert("Asia/Kolkata")

# Filter since launch and night hours
launch = pd.Timestamp(
    "2026-09-28 00:00:00",
    tz="Asia/Kolkata"
)

orders = orders[
    (orders["created_at"] >= launch)
    & (orders["created_at"].dt.hour < 4)
].copy()

# Assign calendar week, starting Monday
orders["week_start"] = (
    orders["created_at"]
    .dt.normalize()
    - pd.to_timedelta(orders["created_at"].dt.dayofweek, unit="D")
)

# Attach experiment groups
data = orders.merge(
    experiment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner",
    validate="many_to_one"
)

# Weekly order counts per group
weekly_orders = (
    data.groupby(["week_start", "experiment_group"])["order_id"]
    .nunique()
    .reset_index(name="night_orders")
)

# Include all assigned users in the denominator
users = experiment.groupby(
    "experiment_group"
)["customer_id"].nunique()

weekly_orders["assigned_users"] = (
    weekly_orders["experiment_group"].map(users)
)

weekly_orders["orders_per_user"] = (
    weekly_orders["night_orders"]
    / weekly_orders["assigned_users"]
)

weekly_table = weekly_orders.pivot(
    index="week_start",
    columns="experiment_group",
    values="orders_per_user"
).fillna(0)

weekly_table["lift_pct"] = (
    (weekly_table["free_delivery"] - weekly_table["control"])
    / weekly_table["control"] * 100
)

print("\n========== WEEKLY NOVELTY ANALYSIS ==========")
print(weekly_table.round(4).to_string())

# Compare early and later weeks
weekly_table["week_number"] = range(1, len(weekly_table) + 1)

early = weekly_table[weekly_table["week_number"] <= 2]
later = weekly_table[weekly_table["week_number"] > 2]

print("\n========== EARLY VS LATER PERIOD ==========")
print("Early period average lift:", round(early["lift_pct"].mean(), 2), "%")
print("Later period average lift:", round(later["lift_pct"].mean(), 2), "%")

print("\nNOVELTY ANALYSIS COMPLETED")
