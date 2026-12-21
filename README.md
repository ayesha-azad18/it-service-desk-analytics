# IT Service Desk Performance & Risk Analytics

> **Status:** In progress

## The business question

Why do IT support tickets miss their service deadlines (SLAs), and what should the support organization fix first?

## Key findings

**36.6% of tickets (9,115 of 24,918) missed their deadline.** Three patterns stand out:

**1. Every handoff makes a missed deadline more likely.**
Tickets that stayed with their first assignee missed 21.6% of the time. Tickets reassigned 3 or more times missed 75% of the time, and their median time to resolve grew from under 1 hour to about 192 hours. Nearly half of all tickets (46%) were reassigned at least once.

| Times reassigned | Tickets | Missed deadline | Median hours to resolve |
|---|---|---|---|
| 0 | 13,549 | 21.6% | 0.7 |
| 1 | 6,238 | 42.9% | 42.0 |
| 2 | 2,283 | 60.1% | 103.0 |
| 3 or more | 2,848 | 75.0% | 191.9 |

**2. Waiting on the user is a major bottleneck.**
Before a ticket is resolved, 30% of its time is spent in "Awaiting User Info". Tickets that ever waited on the user missed 70.7% of the time, compared with 27.0% for tickets that never did.

**3. The most urgent tickets almost always miss.**
98.1% of Critical and 99.5% of High priority tickets missed their deadline, with median resolution times of 80 and 38 hours. This points to targets that don't match how the work is actually handled, or a missing fast-track process for urgent issues.

**Also worth noting:** misses are concentrated. 10 of 52 problem categories account for 72% of missed deadlines, and team miss rates range from 11% to 75% (teams with 200+ tickets).

**Initial recommendations**
1. Route tickets to the right team at intake, to reduce handoffs
2. Add follow-up rules and clear time limits for tickets waiting on the user
3. Review Critical and High targets, and set up a dedicated escalation path

**Limitations:** these are associations, not proven causes. Harder tickets may be both reassigned more often and slower to fix. The data comes from one anonymized company, almost entirely March to May 2016, and doesn't show whether the deadline clock pauses while waiting on the user.

All queries are in [`sql/02_analysis.sql`](sql/02_analysis.sql).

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
- [x] Write SQL queries to find where and why tickets miss deadlines
- [ ] Build an Excel model of what delays cost
- [ ] Build a Power BI dashboard
- [ ] Build a model that flags tickets likely to miss their deadline
- [ ] Write an executive summary with recommendations

## Data credit

Amaral, C., Fantinato, M., & Peres, S. (2018). *Incident management process enriched event log* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C57S4H

Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
