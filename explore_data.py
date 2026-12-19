import pandas as pd

# Open the data. A "?" in this file means the value is missing.
df = pd.read_csv("data/raw/incident_event_log.csv", na_values="?")

print("Rows:", len(df))
print("Columns:", len(df.columns))
print("Tickets:", df["number"].nunique())