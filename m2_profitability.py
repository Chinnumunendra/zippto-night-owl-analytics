
import pandas as pd
import json

# 1. Load cleaned delivered orders and supporting files
orders = pd.read_csv("delivered_orders.csv")
stores = pd.read_csv("stores.csv")
rider_costs = pd.read_csv("cost_rider_by_hour.csv", nrows=24)

with open("cost_sheet.json", "r", encoding="utf-8") as file:
    costs = json.load(file)

# 2. Convert timestamps into IST
orders["created_at"] = pd.to_datetime(
    orders["created_at"], utc=True
).dt.tz_convert("Asia/Kolkata")

# 3. Filter orders since launch
launch_date = pd.Timestamp(
    "2026-09-28 00:00:00",
    tz="Asia/Kolkata"
)

orders = orders[
    orders["created_at"] >= launch_date
].copy()

# 4. Extract date and hour
orders["order_date"] = orders["created_at"].dt.date
orders["hour"] = orders["created_at"].dt.hour

# 5. Classify night and day
orders["period"] = orders["hour"].apply(
    lambda hour: "Night" if 0 <= hour <= 3 else "Day"
)

# 6. Attach store information
orders = orders.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left"
)

# 7. Attach rider cost based on order hour
orders = orders.merge(
    rider_costs,
    on="hour",
    how="left"
)

# 8. Calculate revenue and variable costs
orders["net_revenue"] = (
    costs["gross_margin_on_goods"]
    * (orders["gmv"] - orders["discount"])
    + orders["delivery_fee"]
)

orders["packaging_cost"] = costs["packaging_cost_per_order"]

orders["contribution_before_store_cost"] = (
    orders["net_revenue"]
    - orders["rider_cost_per_order"]
    - orders["packaging_cost"]
)

# 9. Calculate the complete night-store operating cost
first_date = orders["created_at"].min().date()
last_date = orders["created_at"].max().date()

number_of_nights = len(
    pd.date_range(first_date, last_date, freq="D")
)

night_enabled_store_count = int(
    stores["night_enabled"].sum()
)

store_cost_per_night = costs[
    "night_store_cost_per_store_per_night_inr"
]

total_store_cost = (
    number_of_nights
    * night_enabled_store_count
    * store_cost_per_night
)

# 10. Separate night and day orders
night = orders[orders["period"] == "Night"].copy()
day = orders[orders["period"] == "Day"].copy()

# Night orders should all belong to night-enabled stores
print("Night orders at non-night-enabled stores:",
      (~night["night_enabled"]).sum())

# 11. Calculate total contribution before fixed store costs
night_variable_contribution = (
    night["contribution_before_store_cost"].sum()
)

day_contribution = (
    day["contribution_before_store_cost"].sum()
)

# 12. Subtract all night-store costs, including zero-order nights
night_total_contribution = (
    night_variable_contribution - total_store_cost
)

# 13. Calculate contribution margin per order
night_cm_per_order = (
    night_total_contribution / len(night)
)

day_cm_per_order = (
    day_contribution / len(day)
)

# 14. Display results
print("\n========== M2 PROFITABILITY RESULTS ==========")

print("\nORDER COUNTS")
print("Night orders:", len(night))
print("Day orders:", len(day))

print("\nNIGHT STORE COST")
print("Number of nights:", number_of_nights)
print("Night-enabled stores:", night_enabled_store_count)
print("Total store cost: Rs.", round(total_store_cost, 2))
print("Store cost per night order: Rs.",
      round(total_store_cost / len(night), 2))

print("\nNIGHT CONTRIBUTION")
print("Revenue:", round(night["net_revenue"].sum(), 2))
print("Rider cost:", round(night["rider_cost_per_order"].sum(), 2))
print("Packaging cost:", round(night["packaging_cost"].sum(), 2))
print("Contribution before store cost:",
      round(night_variable_contribution, 2))
print("Contribution after store cost:",
      round(night_total_contribution, 2))
print("Night contribution per order:",
      round(night_cm_per_order, 2))

print("\nDAY CONTRIBUTION")
print("Revenue:", round(day["net_revenue"].sum(), 2))
print("Rider cost:", round(day["rider_cost_per_order"].sum(), 2))
print("Packaging cost:", round(day["packaging_cost"].sum(), 2))
print("Day contribution per order:",
      round(day_cm_per_order, 2))

print("\n========== FINAL COMPARISON ==========")
print("Night CM/order: Rs.", round(night_cm_per_order, 2))
print("Day CM/order: Rs.", round(day_cm_per_order, 2))
print("Night minus day: Rs.",
      round(night_cm_per_order - day_cm_per_order, 2))
