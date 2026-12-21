
import pandas as pd

# Load orders dataset
df = pd.read_csv("orders.csv")

print("=" * 60)
print("ORDERS DATASET ANALYSIS")
print("=" * 60)

# 1. Total records
print("\nTotal rows:", len(df))

# 2. Column names
print("\nColumn names:")
print(df.columns.tolist())

# 3. Data types
print("\nData types:")
print(df.dtypes)

# 4. Missing values
print("\nMissing values:")
print(df.isnull().sum())

# 5. Duplicate rows
print("\nDuplicate rows:", df.duplicated().sum())

# 6. Order status
print("\nOrder status:")
print(df["status"].value_counts(dropna=False))

# 7. City distribution
print("\nCity distribution:")
print(df["city"].value_counts(dropna=False))

# 8. First five records
print("\nSample records:")
print(df.head().to_string(index=False))

print("\nINSPECTION COMPLETED")
