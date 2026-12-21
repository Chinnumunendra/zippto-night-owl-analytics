
import pandas as pd
import json

# 1. Load the data
orders = pd.read_csv("delivered_orders.csv")
stores = pd.read_csv("stores.csv")

# 2. Convert timestamps to Indian Standard Time
orders["created_at"] = pd.to_datetime(
    orders["created_at"], utc=True
).dt.tz_convert("Asia/Kolkata")

# 3. Keep orders since launch
launch_date = pd.Timestamp(
    "2026-09-28 00:00:00",
    tz="Asia/Kolkata"
)

orders = orders[orders["created_at"] >= launch_date].copy()

# 4. Extract date and hour
orders["order_date"] = orders["created_at"].dt.date
orders["hour"] = orders["created_at"].dt.hour

# 5. Classify night and day orders
orders["period"] = orders["hour"].apply(
    lambda hour: "Night" if 0 <= hour <= 3 else "Day"
)

# 6. Attach store information
orders = orders.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left"
)

print("\n========== M2 DATA SUMMARY ==========")

print("Delivered orders since launch:", len(orders))

print("\nNight and day order counts:")
print(orders["period"].value_counts())

print("\nNight-enabled stores:")
print(stores["night_enabled"].value_counts())

print("\nOrders by period and night-enabled status:")
print(
    orders.groupby(
        ["period", "night_enabled"],
        dropna=False
    ).size()
)

print("\nUnique night dates:")
print(orders.loc[
    orders["period"] == "Night", "order_date"
].nunique())

print("\nMissing store information:")
print(orders["night_enabled"].isna().sum())

# 7. Read the rider cost table (first 24 rows only)
rider_cost = pd.read_csv(
    "cost_rider_by_hour.csv",
    nrows=24
)

print("\nRider cost table:")
print(rider_cost.to_string(index=False))

# 8. Display the complete cost assumptions
print("\n========== COMPLETE COST SHEET ==========")

with open("cost_sheet.json", "r", encoding="utf-8") as file:
    cost_sheet = json.load(file)
print(json.dumps(cost_sheet, indent=4))
