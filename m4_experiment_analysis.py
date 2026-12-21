
import pandas as pd
import numpy as np
from scipy import stats

# ==========================================
# 1. LOAD DATA
# ==========================================

experiment = pd.read_csv("experiment_assignment.csv")
delivered = pd.read_csv("delivered_orders.csv")

# Convert timestamps to IST
delivered["created_at"] = pd.to_datetime(
    delivered["created_at"], utc=True
).dt.tz_convert("Asia/Kolkata")

# Experiment launch date
launch = pd.Timestamp(
    "2026-09-28 00:00:00",
    tz="Asia/Kolkata"
)

# Keep delivered orders since launch
delivered = delivered[
    delivered["created_at"] >= launch
].copy()

# Identify night orders: 00:00 to 03:59
delivered["hour"] = delivered["created_at"].dt.hour

night_orders = delivered[
    delivered["hour"] < 4
].copy()

# ==========================================
# 2. CUSTOMER-LEVEL DATASET
# ==========================================

# Count night orders for each customer
customer_orders = (
    night_orders.groupby("customer_id")["order_id"]
    .nunique()
    .reset_index(name="night_orders")
)

# Include every assigned customer, including zero-order customers
data = experiment.merge(
    customer_orders,
    on="customer_id",
    how="left",
    validate="one_to_one"
)

data["night_orders"] = data["night_orders"].fillna(0)

# Conversion: at least one night order
data["converted"] = (
    data["night_orders"] >= 1
).astype(int)

control = data[
    data["experiment_group"] == "control"
].copy()

treatment = data[
    data["experiment_group"] == "free_delivery"
].copy()

# ==========================================
# 3. GROUP SUMMARY
# ==========================================

print("\n========== M4 EXPERIMENT SUMMARY ==========")

for name, group in [
    ("CONTROL", control),
    ("FREE DELIVERY", treatment)
]:
    print(f"\n{name}")
    print("Assigned customers:", len(group))
    print("Night orders:", int(group["night_orders"].sum()))
    print(
        "Night order conversion:",
        round(group["converted"].mean() * 100, 2), "%"
    )
    print(
        "Night orders per assigned customer:",
        round(group["night_orders"].mean(), 4)
    )

    buyers = group[group["converted"] == 1]

    print("Customers with night orders:", len(buyers))

    print(
        "Orders per converting customer:",
        round(buyers["night_orders"].mean(), 4)
    )

# ==========================================
# 4. CONVERSION RATE LIFT
# ==========================================

control_conversion = control["converted"].mean()
treatment_conversion = treatment["converted"].mean()

conversion_lift = (
    (treatment_conversion - control_conversion)
    / control_conversion * 100
)

print("\n========== CONVERSION COMPARISON ==========")
print("Control conversion:", round(control_conversion * 100, 2), "%")
print("Treatment conversion:", round(treatment_conversion * 100, 2), "%")
print("Conversion lift:", round(conversion_lift, 2), "%")

# ==========================================
# 5. WELCH'S T-TEST
# ==========================================

# Compare customer-level night order counts
test = stats.ttest_ind(
    treatment["night_orders"],
    control["night_orders"],
    equal_var=False
)

print("\n========== STATISTICAL SIGNIFICANCE ==========")
print("Welch t-statistic:", round(test.statistic, 4))
print("P-value:", test.pvalue)

if test.pvalue < 0.05:
    print("Result: Statistically significant at 5% level")
else:
    print("Result: Not statistically significant at 5% level")

# ==========================================
# 6. 95% BOOTSTRAP CONFIDENCE INTERVAL
# ==========================================

rng = np.random.default_rng(42)

control_values = control["night_orders"].to_numpy()
treatment_values = treatment["night_orders"].to_numpy()

bootstrap_differences = []

for _ in range(5000):
    control_sample = rng.choice(
        control_values,
        size=len(control_values),
        replace=True
    )

    treatment_sample = rng.choice(
        treatment_values,
        size=len(treatment_values),
        replace=True
    )

    difference = (
        treatment_sample.mean() - control_sample.mean()
    )

    bootstrap_differences.append(difference)

lower, upper = np.percentile(
    bootstrap_differences,
    [2.5, 97.5]
)

print("\n========== 95% CONFIDENCE INTERVAL ==========")
print("Difference in orders per assigned customer:")
print(
    round(treatment_values.mean() - control_values.mean(), 4)
)

print("95% CI lower:", round(lower, 4))
print("95% CI upper:", round(upper, 4))

print("\nM4 INITIAL ANALYSIS COMPLETED")
