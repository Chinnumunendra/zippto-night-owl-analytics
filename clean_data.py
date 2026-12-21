
import pandas as pd

# 1. Load original data
df = pd.read_csv("orders.csv")

print("Original rows:", len(df))

# 2. Remove exact duplicate rows
df = df.drop_duplicates()

print("After exact duplicate removal:", len(df))

# 3. Convert timestamps to IST
def convert_to_ist(row):
    timestamp = pd.Timestamp(row["created_at"])

    if timestamp.tzinfo is None:
        # App timestamps are already IST
        return timestamp.tz_localize("Asia/Kolkata")

    # Legacy POS timestamps are UTC
    return timestamp.tz_convert("Asia/Kolkata")

df["created_at"] = df.apply(convert_to_ist, axis=1)

# 4. Remove duplicate order IDs
# Prefer app record over legacy_pos record
df["source_priority"] = df["source_system"].map({
    "app": 1,
    "legacy_pos": 2
})

df = df.sort_values(
    ["order_id", "source_priority"]
)

df = df.drop_duplicates(
    subset="order_id",
    keep="first"
)

df = df.drop(columns=["source_priority"])

print("After order ID deduplication:", len(df))

# 5. Standardise city names
city_mapping = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

df["city"] = (
    df["city"]
    .str.strip()
    .str.lower()
    .map(city_mapping)
)

# 6. Exclude test orders
df = df[df["is_test"] == False].copy()

# Save all valid non-test orders
df.to_csv("cleaned_orders.csv", index=False)

# 7. Delivered orders for order-level analysis
delivered = df[df["status"] == "DELIVERED"].copy()

delivered.to_csv("delivered_orders.csv", index=False)

print("\nCLEANING SUMMARY")
print("Cleaned non-test rows:", len(df))
print("Delivered orders:", len(delivered))
print("Refunded records:", (df["status"] == "REFUNDED").sum())
print("Cancelled records:", (df["status"] == "CANCELLED").sum())
print("Remaining duplicate order IDs:",
      df["order_id"].duplicated().sum())

print("\nCITY COUNTS")
print(df["city"].value_counts())

print("\nCLEANING COMPLETED")
