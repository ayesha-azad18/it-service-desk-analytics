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

## Plan

- [x] Load the data and check row and ticket counts
- [ ] Clean the data and build one row per ticket
- [ ] Design the database and write SQL queries
- [ ] Build an Excel model of what delays cost
- [ ] Build a Power BI dashboard
- [ ] Build a model that flags tickets likely to miss their deadline
- [ ] Write an executive summary with recommendations

## Data credit

Amaral, C., Fantinato, M., & Peres, S. (2018). *Incident management process enriched event log* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C57S4H

Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
