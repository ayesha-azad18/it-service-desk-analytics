import pandas as pd
from pathlib import Path

# 1. Open the raw data. A "?" means the value is missing.
df = pd.read_csv("data/raw/incident_event_log.csv", na_values="?", low_memory=False)
print("Raw rows:", len(df))

# 2. Remove broken rows (status "-100" isn't a real ticket status)
df = df[df["incident_state"] != "-100"]
print("After removing broken rows:", len(df))

# 3. Turn date text like "29/2/2016 01:16" into real dates
for col in ["opened_at", "sys_updated_at", "resolved_at", "closed_at"]:
    df[col] = pd.to_datetime(df[col], format="%d/%m/%Y %H:%M")

# 4. Put each ticket's updates in order, first to last
df = df.sort_values(["number", "sys_mod_count", "sys_updated_at"])

# 5. Summarize each ticket into one row
groups = df.groupby("number")
final = groups.tail(1).set_index("number")

tickets = pd.DataFrame({
    "ticket_id": final.index,
    "opened_at": final["opened_at"],
    "resolved_at": final["resolved_at"],
    "closed_at": final["closed_at"],
    "priority": final["priority"].str.split(" - ").str[1],
    "impact": final["impact"].str.split(" - ").str[1],
    "urgency": final["urgency"].str.split(" - ").str[1],
    "category": final["category"],
    "contact_type": final["contact_type"],
    "first_team": groups["assignment_group"].first(),
    "final_team": groups["assignment_group"].last(),
    "reassignments": final["reassignment_count"],
    "reopens": final["reopen_count"],
    "updates": groups.size(),
    "used_knowledge_base": final["knowledge"],
    "met_sla": final["made_sla"],
}).reset_index(drop=True)

# 6. New columns worked out from the dates
tickets["hours_to_resolve"] = ((tickets["resolved_at"] - tickets["opened_at"]).dt.total_seconds() / 3600).round(1)
tickets["opened_month"] = tickets["opened_at"].dt.to_period("M").astype(str)

# 7. Save the clean file
Path("data/clean").mkdir(parents=True, exist_ok=True)
tickets.to_csv("data/clean/tickets.csv", index=False)

print("Clean tickets:", len(tickets))
print("Missing values per column:")
print(tickets.isna().sum()[tickets.isna().sum() > 0])