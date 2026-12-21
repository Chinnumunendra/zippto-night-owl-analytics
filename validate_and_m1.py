
import pandas as pd

# --------------------------------
# PART A: Validate duplicate orders
# --------------------------------

raw = pd.read_csv("orders.csv")

duplicate_rows = raw[
    raw["order_id"].duplicated(keep=False)
].copy()

important_columns = [
    "customer_id",
    "store_id",
    "rider_id",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "promised_minutes",
    "delivered_minutes",
    "is_test"
]

print("DUPLICATE RECORD VALIDATION")

for column in important_columns:
    different = (
        duplicate_rows.groupby("order_id")[column]
        .nunique(dropna=False)
        .gt(1)
    )

    print(column, "conflicting order IDs:", different.sum())


# --------------------------------
# PART B: Calculate M1
# --------------------------------

df = pd.read_csv("delivered_orders.csv")

# Convert timestamps to IST
df["created_at"] = pd.to_datetime(
    df["created_at"], utc=True
).dt.tz_convert("Asia/Kolkata")

# Project launch date
launch_date = pd.Timestamp(
    "2026-09-28 00:00:00",
    tz="Asia/Kolkata"
)

# Filter orders since launch
since_launch = df[
    df["created_at"] >= launch_date
].copy()

print("\nM1: DELIVERED ORDERS SINCE LAUNCH")
print("Delivered orders before launch filter:", len(df))
print("Delivered orders since launch:", len(since_launch))

print("\nDate range:")
print(since_launch["created_at"].min())
print(since_launch["created_at"].max())

print("\nM1 CALCULATION COMPLETED")
print("\n========== FULL DATASET VERIFICATION ==========")

df = pd.read_csv("delivered_orders.csv")

df["created_at"] = pd.to_datetime(
    df["created_at"], utc=True
).dt.tz_convert("Asia/Kolkata")

print("Total delivered orders:", len(df))
print("First order date:", df["created_at"].min())
print("Last order date:", df["created_at"].max())