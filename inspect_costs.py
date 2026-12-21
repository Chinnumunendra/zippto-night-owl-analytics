import json
from pathlib import Path

# 1. Read cost_sheet.json
print("\n========== COST SHEET JSON ==========")

with open("cost_sheet.json", "r", encoding="utf-8") as file:
    costs = json.load(file)

print(json.dumps(costs, indent=4))


# 2. Inspect rider cost CSV
print("\n========== RIDER COST CSV ==========")

with open("cost_rider_by_hour.csv", "r", encoding="utf-8") as file:
    for line_number, line in enumerate(file, start=1):
        if line_number <= 50:
            print(f"{line_number}: {line.rstrip()}")


# 3. Inspect store CSV
print("\n========== STORE CSV ==========")

import pandas as pd

stores = pd.read_csv("stores.csv")

print("Columns:", stores.columns.tolist())
print(stores.head(10).to_string(index=False))
print("\nTotal stores:", len(stores))