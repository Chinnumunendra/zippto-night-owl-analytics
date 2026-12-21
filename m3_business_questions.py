
import pandas as pd

# ==========================================
# 1. LOAD DATA
# ==========================================

cleaned = pd.read_csv("cleaned_orders.csv")
delivered = pd.read_csv("delivered_orders.csv")

# Convert timestamps to IST
for df in [cleaned, delivered]:
    df["created_at"] = pd.to_datetime(
        df["created_at"], utc=True
    ).dt.tz_convert("Asia/Kolkata")

# Launch date
launch = pd.Timestamp(
    "2026-09-28 00:00:00",
    tz="Asia/Kolkata"
)

# Filter since launch
cleaned = cleaned[cleaned["created_at"] >= launch].copy()
delivered = delivered[delivered["created_at"] >= launch].copy()

# Identify night and day
for df in [cleaned, delivered]:
    df["hour"] = df["created_at"].dt.hour
    df["period"] = df["hour"].apply(
        lambda h: "Night" if h < 4 else "Day"
    )

print("\n========== M3 BUSINESS QUESTIONS ==========")

# ==========================================
# Q1: TOTAL DELIVERED ORDERS (FULL DATASET)
# ==========================================

all_delivered = pd.read_csv("delivered_orders.csv")
print("\nQ1. Delivered orders across 16 weeks:", len(all_delivered))


# ==========================================
# Q2: NET GMV BY CITY
# Delivered sales minus refunds
# ==========================================

sales_and_refunds = cleaned[
    cleaned["status"].isin(["DELIVERED", "REFUNDED"])
]

city_gmv = (
    sales_and_refunds.groupby("city")["gmv"]
    .sum()
    .sort_values(ascending=False)
)

print("\nQ2. Net GMV by city:")
print(city_gmv.round(2))


# ==========================================
# Q3: NIGHT ORDER SHARE
# ==========================================

night_all = len(cleaned[cleaned["period"] == "Night"])
total_all = len(cleaned)

print("\nQ3. Night order share across all statuses:")
print("Night orders:", night_all)
print("Total orders:", total_all)
print("Night share:", round(night_all / total_all * 100, 2), "%")


# ==========================================
# Q4: AVERAGE ORDER VALUE
# ==========================================

aov = delivered.groupby("period")["gmv"].mean()

print("\nQ4. Average order value:")
print(aov.round(2))


# ==========================================
# Q5: ON-TIME DELIVERY
# ==========================================

delivered["on_time"] = (
    delivered["delivered_minutes"]
    <= delivered["promised_minutes"]
)

on_time = delivered.groupby("period")["on_time"].mean() * 100

print("\nQ5. On-time delivery percentage:")
print(on_time.round(2))


# ==========================================
# Q8: NIGHT REPEAT CUSTOMER RATE
# ==========================================

night_orders = delivered[
    delivered["period"] == "Night"
]

orders_per_customer = (
    night_orders.groupby("customer_id")["order_id"]
    .nunique()
)

customer_count = len(orders_per_customer)
repeat_count = (orders_per_customer >= 2).sum()

repeat_rate = repeat_count / customer_count * 100

print("\nQ8. Night repeat customer rate:")
print("Customers with night orders:", customer_count)
print("Customers with 2+ night orders:", repeat_count)
print("Repeat rate:", round(repeat_rate, 2), "%")


# ==========================================
# Q9: REFUND RATE BY PERIOD
# ==========================================

refunds = cleaned[cleaned["status"] == "REFUNDED"]

refund_gmv = refunds.groupby("period")["gmv"].sum().abs()
delivered_gmv = delivered.groupby("period")["gmv"].sum()

refund_rate = (
    refund_gmv / delivered_gmv * 100
).fillna(0)

print("\nQ9. Refund GMV as percentage of delivered GMV:")
print(refund_rate.round(2))


# ==========================================
# DATA VALIDATION
# ==========================================

print("\n========== VALIDATION ==========")
print("\nOrder status counts:")
print(cleaned["status"].value_counts())

print("\nM3 PARTIAL ANALYSIS COMPLETED")

# ==========================================
# Q10: DUPLICATE ORDER ROWS REMOVED
# ==========================================

raw_orders = pd.read_csv("orders.csv")

exact_duplicates = raw_orders.duplicated().sum()
duplicate_order_rows = raw_orders.duplicated(
    subset=["order_id"]
).sum()

print("\nQ10. Duplicate order rows:")
print("Exact duplicate rows:", exact_duplicates)
print("Additional duplicate order ID rows:", duplicate_order_rows)
print(
    "Total duplicate rows removed:",
    exact_duplicates + duplicate_order_rows
)


# ==========================================
# Q11: RAW ROWS WITH UTC TIMESTAMPS
# ==========================================

utc_rows = (
    raw_orders["source_system"]
    .astype(str)
    .str.lower()
    .eq("legacy_pos")
    .sum()
)

print("\nQ11. Raw rows with UTC timestamps:")
print("UTC timestamp rows:", utc_rows)


# ==========================================
# Q12: EXPERIMENT FILE INSPECTION
# ==========================================

experiment = pd.read_csv("experiment_assignment.csv")

print("\nQ12. Experiment assignment inspection:")
print("Columns:", experiment.columns.tolist())
print("\nFirst five rows:")
print(experiment.head())

print("\nAssignment group counts:")
for col in experiment.columns:
    if experiment[col].nunique() <= 10:
        print("\n", col)
        print(experiment[col].value_counts(dropna=False))

print("\nEXPERIMENT INSPECTION COMPLETED")

# ==========================================
# Q12: FREE DELIVERY EXPERIMENT ANALYSIS
# ==========================================

# Check assignment uniqueness
print("\n========== EXPERIMENT VALIDATION ==========")

print(
    "Duplicate customer assignments:",
    experiment["customer_id"].duplicated().sum()
)

print(
    "Missing experiment groups:",
    experiment["experiment_group"].isna().sum()
)

# Select night delivered orders since launch
night_delivered = delivered[
    delivered["period"] == "Night"
].copy()

# Count night orders per customer
night_order_counts = (
    night_delivered.groupby("customer_id")["order_id"]
    .nunique()
    .reset_index(name="night_orders")
)

# Merge with all assigned customers
experiment_results = experiment.merge(
    night_order_counts,
    on="customer_id",
    how="left",
    validate="one_to_one"
)

# Customers with no night orders get zero
experiment_results["night_orders"] = (
    experiment_results["night_orders"].fillna(0)
)

# Calculate metrics by group
experiment_summary = (
    experiment_results.groupby("experiment_group")
    .agg(
        assigned_users=("customer_id", "nunique"),
        total_night_orders=("night_orders", "sum"),
        avg_night_orders_per_user=("night_orders", "mean")
    )
)

print("\nQ12. Experiment results:")
print(experiment_summary.round(4))

# Calculate percentage lift
treatment = experiment_summary.loc[
    "free_delivery", "avg_night_orders_per_user"
]

control = experiment_summary.loc[
    "control", "avg_night_orders_per_user"
]

lift = ((treatment - control) / control) * 100

print("\nFree delivery average:", round(treatment, 4))
print("Control average:", round(control, 4))
print("Percentage lift:", round(lift, 2), "%")

print("\nQ12 EXPERIMENT ANALYSIS COMPLETED")
