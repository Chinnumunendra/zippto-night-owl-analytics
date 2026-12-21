
import pandas as pd

df = pd.read_csv("orders.csv")

# Check source systems
print("SOURCE SYSTEM COUNTS")
print(df["source_system"].value_counts())

print("\nTIMEZONE FORMAT BY SOURCE")
for source, group in df.groupby("source_system"):
    explicit = group["created_at"].str.contains(
        r"(Z|[+-]\d{2}:?\d{2})$",
        regex=True
    ).sum()

    print(source)
    print("Total:", len(group))
    print("Explicit timezone:", explicit)
    print("Without timezone:", len(group) - explicit)

# Convert timestamps into UTC for comparison
def convert_to_utc(row):
    timestamp = pd.Timestamp(row["created_at"])

    if timestamp.tzinfo is not None:
        return timestamp.tz_convert("UTC")

    if row["source_system"] == "app":
        return timestamp.tz_localize(
            "Asia/Kolkata"
        ).tz_convert("UTC")

    if row["source_system"] == "legacy_pos":
        return timestamp.tz_localize("UTC")

    return pd.NaT

duplicates = df[
    df["order_id"].duplicated(keep=False)
].copy()

duplicates["timestamp_utc"] = duplicates.apply(
    convert_to_utc, axis=1
)

# Check whether the two records for each order
# represent the same actual time
time_matches = (
    duplicates.groupby("order_id")["timestamp_utc"]
    .nunique()
)

print("\nDUPLICATE TIMESTAMP VERIFICATION")
print("Total duplicate order IDs:", len(time_matches))
print("Matching timestamps:", (time_matches == 1).sum())
print("Non-matching timestamps:", (time_matches != 1).sum())

print("\nExamples of non-matching order IDs:")
print(time_matches[time_matches != 1].head(10))

print("\nVERIFICATION COMPLETED")
