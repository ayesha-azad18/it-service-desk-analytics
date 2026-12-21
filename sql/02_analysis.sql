-- IT Service Desk analysis
-- Question: why do tickets miss their deadlines (SLAs), and what should be fixed first?
-- Run each query on its own: click inside it then press Command + Enter.


-- Q1. Overall: how many tickets missed their deadline?
SELECT
    COUNT(*)                                        AS tickets,
    COUNT(*) FILTER (WHERE NOT met_sla)             AS missed,
    ROUND(100.0 * AVG((NOT met_sla)::int), 1)       AS pct_missed
FROM tickets;


-- Q2. By priority: are urgent tickets handled faster?
SELECT
    priority,
    COUNT(*)                                                             AS tickets,
    ROUND(100.0 * AVG((NOT met_sla)::int), 1)                            AS pct_missed,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY hours_to_resolve)::numeric, 1) AS median_hours
FROM tickets
GROUP BY priority
ORDER BY pct_missed DESC;


-- Q3. Reassignments: does passing a ticket around make it late?
SELECT
    CASE WHEN reassignments >= 3 THEN '3 or more' ELSE reassignments::text END AS times_reassigned,
    COUNT(*)                                                             AS tickets,
    ROUND(100.0 * AVG((NOT met_sla)::int), 1)                            AS pct_missed,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY hours_to_resolve)::numeric, 1) AS median_hours
FROM tickets
GROUP BY times_reassigned
ORDER BY times_reassigned;


-- Q4. Handoffs: do tickets that end with a different team miss more often?
SELECT
    CASE WHEN first_team_id IS DISTINCT FROM final_team_id
         THEN 'Changed team' ELSE 'Same team' END                       AS handoff,
    COUNT(*)                                                             AS tickets,
    ROUND(100.0 * AVG((NOT met_sla)::int), 1)                            AS pct_missed
FROM tickets
GROUP BY handoff;


-- Q5. Teams: which teams miss the most deadlines? (teams with 200+ tickets)
WITH team_stats AS (
    SELECT
        tm.team_name,
        COUNT(*)                                   AS tickets,
        ROUND(100.0 * AVG((NOT t.met_sla)::int), 1) AS pct_missed
    FROM tickets t
    JOIN teams tm ON tm.team_id = t.final_team_id
    GROUP BY tm.team_name
    HAVING COUNT(*) >= 200
)
SELECT
    RANK() OVER (ORDER BY pct_missed DESC) AS rank,
    team_name,
    tickets,
    pct_missed
FROM team_stats
ORDER BY rank;


-- Q6. Categories: do a few problem types cause most of the misses? (Pareto)
WITH category_misses AS (
    SELECT
        c.category_name,
        COUNT(*) FILTER (WHERE NOT t.met_sla) AS missed
    FROM tickets t
    JOIN categories c ON c.category_id = t.category_id
    GROUP BY c.category_name
)
SELECT
    category_name,
    missed,
    ROUND(100.0 * SUM(missed) OVER (ORDER BY missed DESC, category_name)
          / SUM(missed) OVER (), 1) AS cumulative_pct_of_misses
FROM category_misses
ORDER BY missed DESC
LIMIT 10;


-- Q7. Process: before a fix, where does a ticket's time go?
-- LEAD() looks ahead to the ticket's next update to measure time in each status.
WITH timeline AS (
    SELECT
        ticket_id,
        state,
        updated_at,
        LEAD(updated_at) OVER (PARTITION BY ticket_id
                               ORDER BY update_number, updated_at, event_id) AS next_update
    FROM ticket_events
)
SELECT
    state,
    ROUND(SUM(EXTRACT(EPOCH FROM next_update - updated_at) / 3600)::numeric, 0) AS total_hours,
    ROUND(100.0 * SUM(EXTRACT(EPOCH FROM next_update - updated_at))
          / SUM(SUM(EXTRACT(EPOCH FROM next_update - updated_at))) OVER (), 1) AS pct_of_time
FROM timeline
WHERE next_update >= updated_at
  AND state NOT IN ('Resolved', 'Closed')
GROUP BY state
ORDER BY total_hours DESC;


-- Q8. Waiting on the user: do these tickets miss more often?
WITH waited AS (
    SELECT DISTINCT ticket_id
    FROM ticket_events
    WHERE state = 'Awaiting User Info'
)
SELECT
    CASE WHEN w.ticket_id IS NOT NULL
         THEN 'Waited on user' ELSE 'Never waited' END AS waiting,
    COUNT(*)                                            AS tickets,
    ROUND(100.0 * AVG((NOT t.met_sla)::int), 1)         AS pct_missed
FROM tickets t
LEFT JOIN waited w ON w.ticket_id = t.ticket_id
GROUP BY waiting;