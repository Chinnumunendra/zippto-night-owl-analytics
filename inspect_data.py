
import pandas as pd
import os

print("ZIPTO NIGHT OWL DATASET")
print("=" * 50)

files = [
    "orders.csv",
    "customers.csv",
    "experiment_assignment.csv",
    "riders.csv",
    "stores.csv"
]

for file in files:

    if not os.path.exists(file):
        print("\nFile not found:", file)
        continue

    print("\nFILE:", file)

    df = pd.read_csv(file, nrows=5)

    print("Columns:", df.columns.tolist())
    print("\nSample records:")
    print(df.head(3).to_string(index=False))

    total_rows = sum(
        len(chunk)
        for chunk in pd.read_csv(file, chunksize=50000)
    )

    print("\nTotal rows:", total_rows)

    print("=" * 50)

import pandas as pd
import os

print("ZIPTO NIGHT OWL DATASET")
print("=" * 50)

files = [
    "orders.csv",
    "customers.csv",
    "experiment_assignment.csv",
    "riders.csv",
    "stores.csv"
]

for file in files:

    if not os.path.exists(file):
        print("\nFile not found:", file)
        continue

    print("\nFILE:", file)

    df = pd.read_csv(file, nrows=5)

    print("Columns:", df.columns.tolist())
    print("\nSample records:")
    print(df.head(3).to_string(index=False))

    total_rows = sum(
        len(chunk)
        for chunk in pd.read_csv(file, chunksize=50000)
    )

    print("\nTotal rows:", total_rows)

    print("=" * 50)
