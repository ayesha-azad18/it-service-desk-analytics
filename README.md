# IT Service Desk Performance & Risk Analytics

> **Status:** In progress

## The business question

Why do IT support tickets miss their service deadlines (SLAs), and what should the support organization fix first?

## The data

- **Source:** real, anonymized incident tickets from an IT company's ServiceNow system
- **Size:** 141,712 ticket updates covering 24,918 tickets, with 36 columns
- **What it tracks:** when each ticket was opened and resolved, its priority, which team handled it, how often it was reassigned or reopened, and whether it met its deadline

The raw data isn't stored in this repository. You can download it from the [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/498/incident+management+process+enriched+event+log) and place it in `data/raw/`.

## Tools

Python (pandas) · SQL (PostgreSQL) · Excel · Power BI · Git and GitHub

## Database design

The cleaned data is loaded into a PostgreSQL database with four connected tables:

| Table | Rows | What it holds |
|---|---|---|
| `teams` | 78 | one row per support team |
| `categories` | 52 | one row per type of problem |
| `tickets` | 24,918 | one row per ticket, with dates, priority, deadline result, and hours to resolve |
| `ticket_events` | 141,707 | every update to every ticket, from the original event log |

![ER diagram](docs/er_diagram.png)

## How to run it

1. Download the data (see above) into `data/raw/`
2. `python clean_data.py` turns the event log into one row per ticket
3. Create a PostgreSQL database called `service_desk`
4. `python load_database.py` builds the tables from `sql/01_create_tables.sql` and loads the data

## Plan

- [x] Load the data and check row and ticket counts
- [x] Clean the data and build one row per ticket
- [x] Design the database and load the data
- [ ] Write SQL queries to find where and why tickets miss deadlines
- [ ] Build an Excel model of what delays cost
- [ ] Build a Power BI dashboard
- [ ] Build a model that flags tickets likely to miss their deadline
- [ ] Write an executive summary with recommendations

## Data credit

Amaral, C., Fantinato, M., & Peres, S. (2018). *Incident management process enriched event log* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C57S4H

Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
