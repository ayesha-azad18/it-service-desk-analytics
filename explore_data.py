import pandas as pd

# Open the data. A "?" in this file means the value is missing.
df = pd.read_csv("data/raw/incident_event_log.csv", na_values="?")

print("Rows:", len(df))
print("Columns:", len(df.columns))
print("Tickets:", df["number"].nunique())


# Keep each ticket's final update, since that's where made_sla is settled
df = df.sort_values(["number", "sys_mod_count"])
final = df.groupby("number").tail(1).copy()

# Work out how many hours each ticket took to resolve
final["opened_at"] = pd.to_datetime(final["opened_at"], format="%d/%m/%Y %H:%M")
final["resolved_at"] = pd.to_datetime(final["resolved_at"], format="%d/%m/%Y %H:%M")
final["hours"] = (final["resolved_at"] - final["opened_at"]).dt.total_seconds() / 3600

print(final["made_sla"].value_counts())
print(final.groupby("made_sla")["hours"].median().round(1))
