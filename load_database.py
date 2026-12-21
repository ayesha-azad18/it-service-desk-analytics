import getpass
import pandas as pd
from sqlalchemy import create_engine, text

# 1. Connect to the service_desk database on this Mac
engine = create_engine(f"postgresql+psycopg://{getpass.getuser()}@localhost:5432/service_desk")

# 2. Open the clean tickets and the raw event log
tickets = pd.read_csv("data/clean/tickets.csv", parse_dates=["opened_at", "resolved_at", "closed_at"])
events = pd.read_csv("data/raw/incident_event_log.csv", na_values="?", low_memory=False)
events = events[events["incident_state"] != "-100"]

# 3. Turn names like "Group 56" into the number 56, so tables can link by ID
def to_id(column):
    return column.str.extract(r"(\d+)$")[0].astype("Int64")

# 4. Build the teams and categories tables
team_names = pd.concat([tickets["first_team"], tickets["final_team"], events["assignment_group"]]).dropna().unique()
teams = pd.DataFrame({"team_name": team_names})
teams["team_id"] = to_id(teams["team_name"])
teams = teams.sort_values("team_id")[["team_id", "team_name"]]

categories = pd.DataFrame({"category_name": tickets["category"].dropna().unique()})
categories["category_id"] = to_id(categories["category_name"])
categories = categories.sort_values("category_id")[["category_id", "category_name"]]

# 5. Swap names for IDs in the tickets table
tickets["category_id"] = to_id(tickets["category"])
tickets["first_team_id"] = to_id(tickets["first_team"])
tickets["final_team_id"] = to_id(tickets["final_team"])
tickets = tickets.drop(columns=["category", "first_team", "final_team", "opened_month"])

# 6. Shape the event log to match the ticket_events table
ticket_events = pd.DataFrame({
    "ticket_id": events["number"],
    "update_number": events["sys_mod_count"],
    "state": events["incident_state"],
    "team_id": to_id(events["assignment_group"]),
    "reassignments": events["reassignment_count"],
    "reopens": events["reopen_count"],
    "met_sla": events["made_sla"],
    "updated_at": pd.to_datetime(events["sys_updated_at"], format="%d/%m/%Y %H:%M"),
})

# 7. Create the tables, then load them in order (parents before children)
with engine.begin() as conn:
    with open("sql/01_create_tables.sql") as f:
        conn.execute(text(f.read()))
    teams.to_sql("teams", conn, if_exists="append", index=False)
    categories.to_sql("categories", conn, if_exists="append", index=False)
    tickets.to_sql("tickets", conn, if_exists="append", index=False)
    ticket_events.to_sql("ticket_events", conn, if_exists="append", index=False, chunksize=10000)

# 8. Check what was loaded
with engine.connect() as conn:
    for table in ["teams", "categories", "tickets", "ticket_events"]:
        count = conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
        print(f"{table}: {count:,} rows")