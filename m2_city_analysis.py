
import pandas as pd
import json

# 1. Load files
orders = pd.read_csv("delivered_orders.csv")
stores = pd.read_csv("stores.csv")
rider_costs = pd.read_csv("cost_rider_by_hour.csv", nrows=24)

with open("cost_sheet.json", "r") as file:
    costs = json.load(file)

# 2. Convert timestamps to IST
orders["created_at"] = pd.to_datetime(
    orders["created_at"], utc=True
).dt.tz_convert("Asia/Kolkata")

# 3. Filter since launch
launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

orders = orders[
    orders["created_at"] >= launch
].copy()

# 4. Identify night orders
orders["hour"] = orders["created_at"].dt.hour
orders["order_date"] = orders["created_at"].dt.date

night = orders[
    orders["hour"].between(0, 3)
].copy()

# 5. Attach store information
night = night.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left"
)

# Use the city already present in orders.csv
night = night.merge(
    rider_costs,
    on="hour",
    how="left"
)

# 6. Calculate revenue
night["net_revenue"] = (
    costs["gross_margin_on_goods"]
    * (night["gmv"] - night["discount"])
    + night["delivery_fee"]
)

# 7. Calculate variable contribution
night["variable_contribution"] = (
    night["net_revenue"]
    - night["rider_cost_per_order"]
    - costs["packaging_cost_per_order"]
)

# 8. Calculate the number of calendar nights
first_date = night["order_date"].min()
last_date = night["order_date"].max()

number_of_nights = len(
    pd.date_range(first_date, last_date, freq="D")
)

# 9. Calculate fixed store cost by city
city_stores = (
    stores[stores["night_enabled"]]
    .groupby("city")["store_id"]
    .nunique()
)

city_store_cost = (
    city_stores
    * number_of_nights
    * costs["night_store_cost_per_store_per_night_inr"]
)

# 10. Group orders by city
result = night.groupby("city").agg(
    night_orders=("order_id", "count"),
    variable_contribution=("variable_contribution", "sum")
)

# 11. Subtract city-specific store costs
result["store_cost"] = city_store_cost.reindex(
    result.index, fill_value=0
)

result["total_contribution"] = (
    result["variable_contribution"]
    - result["store_cost"]
)

# 12. Contribution per night order
result["contribution_per_night_order"] = (
    result["total_contribution"]
    / result["night_orders"]
)

# 13. Sort worst to best
result = result.sort_values(
    "contribution_per_night_order"
)

print("\n========== NIGHT CONTRIBUTION BY CITY ==========")
print(result.round(2).to_string())

print("\n========== WORST PERFORMING CITY ==========")
print("City:", result.index[0])
print(
    "Contribution per night order:",
    round(result.iloc[0]["contribution_per_night_order"], 2)
)
