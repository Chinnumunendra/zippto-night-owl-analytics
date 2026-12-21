
import pandas as pd
import statsmodels.formula.api as smf

# ---------------------------------
# 1. LOAD DATA
# ---------------------------------

customers = pd.read_csv("customers.csv")
experiment = pd.read_csv("experiment_assignment.csv")
orders = pd.read_csv("delivered_orders.csv")

# Convert dates
customers["signup_date"] = pd.to_datetime(customers["signup_date"])
experiment["assigned_at"] = pd.to_datetime(experiment["assigned_at"])

# Customer-level dataset
data = experiment.merge(
    customers,
    on="customer_id",
    how="left",
    validate="one_to_one"
)

# Customer tenure
data["tenure_days"] = (
    data["assigned_at"] - data["signup_date"]
).dt.days

# ---------------------------------
# 2. PREPARE NIGHT ORDERS
# ---------------------------------

orders["created_at"] = pd.to_datetime(
    orders["created_at"],
    utc=True
).dt.tz_convert("Asia/Kolkata")

launch_date = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

orders = orders[
    (orders["created_at"] >= launch_date) &
    (orders["created_at"].dt.hour < 4)
].copy()

# Count night orders per customer
night_counts = (
    orders.groupby("customer_id")["order_id"]
    .nunique()
    .reset_index(name="night_orders")
)

# Attach night orders to every assigned customer
data = data.merge(
    night_counts,
    on="customer_id",
    how="left",
    validate="one_to_one"
)

data["night_orders"] = data["night_orders"].fillna(0)

data["converted"] = (
    data["night_orders"] >= 1
).astype(int)

data["treatment"] = (
    data["experiment_group"] == "free_delivery"
).astype(int)

# ---------------------------------
# 3. REGRESSION: NIGHT ORDER COUNT
# ---------------------------------

print("\n========== ADJUSTED ORDER COUNT MODEL ==========")

count_model = smf.ols(
    "night_orders ~ treatment + C(city) + tenure_days",
    data=data
).fit(cov_type="HC3")

print(count_model.summary())

print("\nAdjusted treatment effect:")
print(round(count_model.params["treatment"], 4))

print("Adjusted treatment p-value:")
print(round(count_model.pvalues["treatment"], 6))

print("Adjusted treatment 95% confidence interval:")
print(count_model.conf_int().loc["treatment"].round(4).tolist())

# ---------------------------------
# 4. REGRESSION: CONVERSION
# ---------------------------------

print("\n========== ADJUSTED CONVERSION MODEL ==========")

conversion_model = smf.logit(
    "converted ~ treatment + C(city) + tenure_days",
    data=data
).fit(disp=False)

print(conversion_model.summary())

print("\nAdjusted conversion treatment coefficient:")
print(round(conversion_model.params["treatment"], 4))

print("Adjusted conversion p-value:")
print(round(conversion_model.pvalues["treatment"], 6))

# ---------------------------------
# 5. INTERPRETATION
# ---------------------------------

print("\n========== FINAL RESULT ==========")

if count_model.pvalues["treatment"] < 0.05:
    print("Adjusted night-order count effect is statistically significant.")
else:
    print("Adjusted night-order count effect is not statistically significant.")

if conversion_model.pvalues["treatment"] < 0.05:
    print("Adjusted conversion effect is statistically significant.")
else:
    print("Adjusted conversion effect is not statistically significant.")

print("\nADJUSTED ANALYSIS COMPLETED")
