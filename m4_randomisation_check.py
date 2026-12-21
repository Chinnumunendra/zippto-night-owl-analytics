
import pandas as pd
from scipy.stats import chi2_contingency, ttest_ind

# Load datasets
customers = pd.read_csv("customers.csv")
experiment = pd.read_csv("experiment_assignment.csv")

# Merge customer information with experiment assignment
data = experiment.merge(
    customers,
    on="customer_id",
    how="left",
    validate="one_to_one"
)

# Convert dates
data["signup_date"] = pd.to_datetime(data["signup_date"])
data["assigned_at"] = pd.to_datetime(data["assigned_at"])

# Calculate customer tenure in days at assignment
data["tenure_days"] = (
    data["assigned_at"] - data["signup_date"]
).dt.days

print("\n========== GROUP SIZES ==========")
print(data["experiment_group"].value_counts())

# --------------------------------
# 1. CITY DISTRIBUTION
# --------------------------------

print("\n========== CITY DISTRIBUTION (%) ==========")

city_table = pd.crosstab(
    data["city"],
    data["experiment_group"],
    normalize="columns"
) * 100

print(city_table.round(2))

# Chi-square test for city balance
city_counts = pd.crosstab(
    data["city"],
    data["experiment_group"]
)

chi2, p_value, dof, expected = chi2_contingency(city_counts)

print("\nCity balance chi-square p-value:", round(p_value, 4))

# --------------------------------
# 2. CUSTOMER TENURE
# --------------------------------

print("\n========== CUSTOMER TENURE ==========")

tenure_summary = data.groupby("experiment_group")[
    "tenure_days"
].agg(["count", "mean", "median", "std"])

print(tenure_summary.round(2))

control = data.loc[
    data["experiment_group"] == "control",
    "tenure_days"
]

treatment = data.loc[
    data["experiment_group"] == "free_delivery",
    "tenure_days"
]

t_stat, tenure_p = ttest_ind(
    control,
    treatment,
    equal_var=False
)

print("\nTenure Welch t-test p-value:", round(tenure_p, 4))

# --------------------------------
# 3. FINAL INTERPRETATION
# --------------------------------

print("\n========== RANDOMISATION CHECK ==========")

if p_value >= 0.05:
    print("City distribution: No statistically significant difference.")
else:
    print("City distribution: Statistically significant difference.")

if tenure_p >= 0.05:
    print("Customer tenure: No statistically significant difference.")
else:
    print("Customer tenure: Statistically significant difference.")

print("\nRANDOMISATION CHECK COMPLETED")
