# IT Service Desk Performance & Risk Analytics

**By Ayesha Azad**

> **Status:** Complete

**Short on time?** Read the one-page [executive summary](docs/executive_summary.md).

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

**Recommendations**
1. Route tickets to the right team at intake, to reduce handoffs
2. Add follow-up rules and clear time limits for tickets waiting on the user
3. Review Critical and High targets, and set up a dedicated escalation path

**Limitations:** these are associations, not proven causes. Harder tickets may be both reassigned more often and slower to fix. The data comes from one anonymized company, almost entirely March to May 2016, and doesn't show whether the deadline clock pauses while waiting on the user.

**March 2016 was much worse than the other months:** about 60% of tickets missed, compared with 23% in April and 22% in May. The data doesn't explain why. The handoff and priority patterns appear in all three months, but March raises the overall 36.6% miss rate.

All queries are in [`sql/02_analysis.sql`](sql/02_analysis.sql).

## Dashboard

A two-page Power BI report, with measures written in DAX. The file is [`powerbi/service_desk_dashboard.pbix`](powerbi/service_desk_dashboard.pbix), which opens in Power BI Desktop.

**Overview:** overall miss rate, and how it changes with priority and number of handoffs

![Dashboard overview page](docs/dashboard_overview.png)

**Teams and categories:** which teams miss most often, and which problem types cause the most missed deadlines

![Dashboard teams and categories page](docs/dashboard_teams_categories.png)

## Cost model

The Excel model in [`excel/cost_model.xlsx`](excel/cost_model.xlsx) estimates what handoffs and missed deadlines cost, and whether reducing handoffs would pay off. **Ticket counts are real. Dollar amounts are illustrative**, because the dataset has no cost information.

Handoffs and missed deadlines cost an estimated **$628,000** over the roughly 3 months the data covers.

| Scenario | Handoffs avoided | Saved per year | First-year net savings | New miss rate |
|---|---|---|---|---|
| Low | 10% | $135,000 | $75,000 | 35.8% |
| Medium | 25% | $338,000 | $278,000 | 34.7% |
| High | 40% | $541,000 | $481,000 | 33.6% |

- **Main assumptions:** IT staff cost $45 per hour ([BLS May 2025 mean wage](https://www.bls.gov/news.release/ocwage.t01.htm) of $32.37, times 1.4 for benefits), 15 minutes lost per handoff, 1 hour of employee time lost per missed deadline, and a one-time cost of $60,000 for the fix. All of them can be changed in the Assumptions tab.
- **What it shows:** most of the savings come from IT staff time. The miss rate improves only slightly, so fewer handoffs alone would not solve the deadline problem.
- **Yearly figures** assume the 3-month ticket volume and miss rate continue all year. March had an unusually high miss rate, so the cost of missed deadlines may be overstated.

## Prediction model

[`predict_misses.py`](predict_misses.py) estimates how likely a ticket is to miss its deadline, using only what is known when it is opened: priority, category, first team, contact type, hour, and weekday. Handoffs are left out on purpose, because they haven't happened yet at that point.

The models learned from the oldest 75% of tickets and were tested on the newest 25% (6,230 tickets), where 23.0% missed.

| Flagging 20% of new tickets | Really missed | Share of all misses caught |
|---|---|---|
| At random (expected) | 23.0% | 20% |
| Logistic regression | 50.8% | 44.3% |
| Random forest | 53.2% | 46.4% |

Both models scored an AUC of 0.78. Flagging tickets this way finds about twice as many misses as picking at random, but close to half of the flagged tickets would have met their deadline anyway. It suits deciding what to check first, not automatic decisions.

## AWS pipeline

A small automated pipeline built with Amazon S3 and AWS Lambda. Uploading `tickets.csv` to the bucket's `uploads/` folder triggers a Python function, [`aws/lambda_function.py`](aws/lambda_function.py), which counts missed deadlines by number of handoffs and saves [`summary.csv`](aws/summary.csv) to `results/`.

![S3 trigger connected to the Lambda function, and the results folder it created](docs/aws_pipeline.png)

- **Checked:** the summary matches the SQL results exactly (21.6%, 42.9%, 60.1%, and 75.0% missed for 0, 1, 2, and 3 or more handoffs).
- **Avoiding loops:** the function writes to the same bucket it reads from, so the trigger only watches `uploads/`. Otherwise each result would set it off again.
- **Not running now:** it was built and tested in a temporary AWS Academy sandbox, which is deleted after each session.

## The data

- **Source:** real, anonymized incident tickets from an IT company's ServiceNow system
- **Size:** 141,712 ticket updates covering 24,918 tickets, with 36 columns
- **What it tracks:** when each ticket was opened and resolved, its priority, which team handled it, how often it was reassigned or reopened, and whether it met its deadline

The raw data isn't stored in this repository. You can download it from the [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/498/incident+management+process+enriched+event+log) and place it in `data/raw/`.

## Tools

Python (pandas, scikit-learn) · SQL (PostgreSQL) · Excel · Power BI · AWS (S3, Lambda) · Git and GitHub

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
5. `python predict_misses.py` trains and tests the prediction models

## What I did

- [x] Load the data and check row and ticket counts
- [x] Clean the data and build one row per ticket
- [x] Design the database and load the data
- [x] Write SQL queries to find where and why tickets miss deadlines
- [x] Build an Excel model of what delays cost
- [x] Build a Power BI dashboard
- [x] Build a model that flags tickets likely to miss their deadline
- [x] Build an automated summary pipeline on AWS
- [x] Write an executive summary with recommendations

## Data credit

Amaral, C., Fantinato, M., & Peres, S. (2018). *Incident management process enriched event log* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C57S4H

Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
