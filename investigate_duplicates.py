
import pandas as pd

df = pd.read_csv("orders.csv")

# Find every row whose order ID appears more than once
duplicate_orders = df[
    df["order_id"].duplicated(keep=False)
].sort_values("order_id")

print("Total rows belonging to duplicate order IDs:",
      len(duplicate_orders))

print("\nFirst 20 duplicate order IDs:")
print(duplicate_orders.head(20).to_string(index=False))

# Check whether duplicate IDs have different statuses
print("\nStatus distribution among duplicate IDs:")
print(duplicate_orders["status"].value_counts())

# Count how many distinct versions each order ID has
versions = (
    duplicate_orders.groupby("order_id")
    .size()
    .value_counts()
    .sort_index()
)

print("\nNumber of order IDs by number of rows:")
print(versions)

# Check whether duplicate IDs have conflicting records
columns_to_check = [
    "customer_id", "store_id", "city", "created_at",
    "status", "gmv", "discount", "delivery_fee"
]

conflicts = (
    duplicate_orders.groupby("order_id")[columns_to_check]
    .nunique()
)

conflicting_ids = conflicts[(conflicts > 1).any(axis=1)]

print("\nOrder IDs with conflicting information:",
      len(conflicting_ids))

print("\nExamples of conflicting order IDs:")
print(conflicting_ids.head(10))

print("\nDUPLICATE INVESTIGATION COMPLETED")
