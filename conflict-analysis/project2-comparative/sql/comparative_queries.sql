-- =============================================================================
-- PROJECT 2: Comparative Conflict Analysis — SQL Queries
-- =============================================================================
-- Author  : Ramesh Kadariya (rameshkadariya.com.np)
-- Database: SQLite (comparative_conflict.db)
-- Tables  : pak_india_events, ukr_russia_events
-- =============================================================================


-- ═════════════════════════════════════════════════════════
--  PART A: PAKISTAN–INDIA QUERIES
-- ═════════════════════════════════════════════════════════

-- A.1 Annual summary with nuclear tension
SELECT
    year,
    COUNT(*)                                          AS events,
    SUM(total_fatalities)                             AS total_killed,
    SUM(security_forces_killed)                       AS sf_killed,
    SUM(militants_killed)                             AS militants_killed,
    SUM(civilians_killed)                             AS civilians,
    ROUND(AVG(nuclear_tension_index), 3)              AS avg_nuke_tension,
    MAX(nuclear_tension_index)                        AS peak_nuke_tension,
    ROUND(AVG(total_fatalities), 2)                   AS avg_fat_per_event
FROM pak_india_events
GROUP BY year
ORDER BY year;


-- A.2 High nuclear-risk events (tension index >= 0.60)
SELECT
    event_id,
    event_date,
    event_type,
    location,
    region,
    total_fatalities,
    nuclear_tension_index,
    weapons_used,
    initiating_actor,
    target_actor,
    data_confidence
FROM pak_india_events
WHERE nuclear_tension_index >= 0.60
ORDER BY nuclear_tension_index DESC;


-- A.3 Event type lethality ranking
SELECT
    event_type,
    COUNT(*)                                          AS occurrences,
    SUM(total_fatalities)                             AS total_fatalities,
    ROUND(AVG(total_fatalities), 2)                   AS avg_intensity,
    MAX(total_fatalities)                             AS worst_single_event,
    SUM(security_forces_killed)                       AS sf_killed,
    SUM(militants_killed)                             AS militants_killed,
    SUM(civilians_killed)                             AS civilian_deaths,
    ROUND(100.0 * SUM(civilians_killed)
        / NULLIF(SUM(total_fatalities), 0), 1)        AS civilian_pct
FROM pak_india_events
GROUP BY event_type
ORDER BY total_fatalities DESC;


-- A.4 Location-level analysis with nuclear correlation
SELECT
    location,
    region,
    COUNT(*)                                          AS events,
    SUM(total_fatalities)                             AS total_fatalities,
    SUM(security_forces_killed)                       AS sf_killed,
    SUM(civilians_killed)                             AS civilian_deaths,
    ROUND(AVG(nuclear_tension_index), 3)              AS avg_nuclear_tension,
    MAX(nuclear_tension_index)                        AS peak_nuclear_tension
FROM pak_india_events
GROUP BY location, region
ORDER BY total_fatalities DESC;


-- A.5 Weapons effectiveness ranking
SELECT
    weapons_used,
    COUNT(*)                                          AS events,
    SUM(total_fatalities)                             AS total_fatalities,
    ROUND(AVG(total_fatalities), 2)                   AS avg_fatalities,
    SUM(civilians_killed)                             AS civilian_deaths,
    ROUND(100.0 * SUM(civilians_killed)
        / NULLIF(SUM(total_fatalities), 0), 1)        AS civilian_pct
FROM pak_india_events
GROUP BY weapons_used
ORDER BY total_fatalities DESC;


-- A.6 YoY trend with moving average (nuclear tension)
WITH monthly_tension AS (
    SELECT
        year_month,
        ROUND(AVG(nuclear_tension_index), 4)          AS avg_tension,
        COUNT(*)                                      AS events
    FROM pak_india_events
    GROUP BY year_month
)
SELECT
    year_month,
    avg_tension,
    events,
    ROUND(AVG(avg_tension) OVER (
        ORDER BY year_month
        ROWS BETWEEN 5 PRECEDING AND CURRENT ROW
    ), 4)                                             AS rolling_6m_tension
FROM monthly_tension
ORDER BY year_month;


-- A.7 Actor-level analysis
SELECT
    initiating_actor,
    COUNT(*)                                          AS events,
    SUM(total_fatalities)                             AS total_killed,
    ROUND(AVG(total_fatalities), 2)                   AS avg_killed,
    SUM(militants_killed)                             AS militants_killed,
    SUM(security_forces_killed)                       AS sf_killed,
    SUM(civilians_killed)                             AS civilians_killed,
    ROUND(AVG(nuclear_tension_index), 3)              AS avg_nuke_tension
FROM pak_india_events
GROUP BY initiating_actor
HAVING COUNT(*) >= 5
ORDER BY total_killed DESC;


-- A.8 Escalation detection — months exceeding 1.5× average events
WITH monthly_events AS (
    SELECT year_month, COUNT(*) AS event_count, SUM(total_fatalities) AS fatalities
    FROM pak_india_events GROUP BY year_month
),
avg_stats AS (
    SELECT AVG(event_count) AS avg_events FROM monthly_events
)
SELECT m.year_month, m.event_count, m.fatalities,
       ROUND(m.event_count / a.avg_events, 2) AS intensity_ratio
FROM monthly_events m, avg_stats a
WHERE m.event_count > 1.5 * a.avg_events
ORDER BY intensity_ratio DESC;


-- ═════════════════════════════════════════════════════════
--  PART B: UKRAINE–RUSSIA QUERIES
-- ═════════════════════════════════════════════════════════

-- B.1 Annual war statistics with territory
SELECT
    year,
    COUNT(*)                                          AS events,
    SUM(total_fatalities)                             AS total_killed,
    SUM(russian_casualties)                           AS russian_dead,
    SUM(ukrainian_casualties)                         AS ukrainian_dead,
    SUM(civilian_deaths)                              AS civilian_dead,
    ROUND(CAST(SUM(russian_casualties) AS FLOAT)
        / NULLIF(SUM(ukrainian_casualties), 0), 3)   AS ru_ua_ratio,
    ROUND(SUM(territory_change_km2), 1)               AS net_territory_km2,
    ROUND(AVG(total_fatalities), 2)                   AS avg_fat_per_event
FROM ukr_russia_events
GROUP BY year
ORDER BY year;


-- B.2 Front-line intensity by oblast
SELECT
    oblast,
    front_region,
    COUNT(*)                                          AS events,
    SUM(total_fatalities)                             AS total_fatalities,
    SUM(russian_casualties)                           AS ru_casualties,
    SUM(ukrainian_casualties)                         AS ua_casualties,
    ROUND(CAST(SUM(russian_casualties) AS FLOAT)
        / NULLIF(SUM(ukrainian_casualties), 0), 3)   AS ru_ua_ratio,
    SUM(civilian_deaths)                              AS civilian_deaths,
    ROUND(SUM(territory_change_km2), 1)               AS territory_change_km2,
    ROUND(AVG(total_fatalities), 2)                   AS avg_intensity
FROM ukr_russia_events
GROUP BY oblast, front_region
ORDER BY total_fatalities DESC;


-- B.3 Munitions lethality analysis
SELECT
    munitions_used,
    COUNT(*)                                          AS events,
    SUM(total_fatalities)                             AS fatalities,
    SUM(civilian_deaths)                              AS civilian_deaths,
    ROUND(AVG(total_fatalities), 2)                   AS avg_kill_per_use,
    MAX(total_fatalities)                             AS max_single_event,
    ROUND(100.0 * SUM(civilian_deaths)
        / NULLIF(SUM(total_fatalities), 0), 1)        AS civilian_pct
FROM ukr_russia_events
GROUP BY munitions_used
ORDER BY fatalities DESC;


-- B.4 Monthly attrition with running totals
SELECT
    year_month,
    SUM(total_fatalities)                             AS monthly_fatalities,
    SUM(russian_casualties)                           AS ru_dead,
    SUM(ukrainian_casualties)                         AS ua_dead,
    SUM(civilian_deaths)                              AS civilian_dead,
    ROUND(CAST(SUM(russian_casualties) AS FLOAT)
        / NULLIF(SUM(ukrainian_casualties), 0), 2)   AS ru_ua_ratio,
    SUM(SUM(total_fatalities)) OVER (
        ORDER BY year_month
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    )                                                 AS cumulative_fatalities,
    COUNT(*)                                          AS events
FROM ukr_russia_events
GROUP BY year_month
ORDER BY year_month;


-- B.5 Deadliest single events
SELECT
    event_id,
    event_date,
    event_type,
    oblast,
    total_fatalities,
    russian_casualties,
    ukrainian_casualties,
    civilian_deaths,
    munitions_used,
    attacking_force,
    data_confidence
FROM ukr_russia_events
ORDER BY total_fatalities DESC
LIMIT 25;


-- B.6 Event type breakdown
SELECT
    event_type,
    COUNT(*)                                          AS occurrences,
    SUM(total_fatalities)                             AS total_fatalities,
    ROUND(AVG(total_fatalities), 2)                   AS avg_fatalities,
    SUM(civilian_deaths)                              AS civilian_deaths,
    ROUND(100.0 * SUM(civilian_deaths)
        / NULLIF(SUM(total_fatalities), 0), 1)        AS civilian_pct,
    ROUND(SUM(territory_change_km2), 1)               AS territory_impact_km2
FROM ukr_russia_events
GROUP BY event_type
ORDER BY total_fatalities DESC;


-- B.7 Territory gains/losses over time
SELECT
    year_month,
    ROUND(SUM(territory_change_km2), 2)               AS monthly_territory_change,
    SUM(SUM(territory_change_km2)) OVER (
        ORDER BY year_month
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    )                                                 AS cumulative_territory_km2,
    COUNT(*)                                          AS events,
    SUM(total_fatalities)                             AS fatalities
FROM ukr_russia_events
GROUP BY year_month
ORDER BY year_month;


-- B.8 Attacking vs defending force breakdown
SELECT
    attacking_force,
    COUNT(*)                                          AS attacks_initiated,
    SUM(total_fatalities)                             AS total_killed,
    ROUND(AVG(total_fatalities), 2)                   AS avg_killed,
    SUM(civilian_deaths)                              AS civilians_killed,
    ROUND(SUM(territory_change_km2), 1)               AS territory_gained_km2
FROM ukr_russia_events
GROUP BY attacking_force
HAVING COUNT(*) >= 10
ORDER BY total_killed DESC;


-- ═════════════════════════════════════════════════════════
--  PART C: COMPARATIVE CROSS-TABLE QUERIES
-- ═════════════════════════════════════════════════════════

-- C.1 Normalized comparison (per 100 events)
SELECT 'Pakistan-India'                               AS conflict,
    COUNT(*)                                          AS total_events,
    ROUND(100.0 * SUM(civilians_killed)
        / NULLIF(SUM(total_fatalities), 0), 1)        AS civilian_pct,
    ROUND(AVG(total_fatalities), 2)                   AS avg_fat_per_event,
    ROUND(AVG(nuclear_tension_index), 3)              AS nuclear_risk_index
FROM pak_india_events
UNION ALL
SELECT 'Ukraine-Russia',
    COUNT(*),
    ROUND(100.0 * SUM(civilian_deaths)
        / NULLIF(SUM(total_fatalities), 0), 1),
    ROUND(AVG(total_fatalities), 2),
    0.000
FROM ukr_russia_events;


-- C.2 Yearly fatality comparison (overlapping years 2022–2025)
SELECT y.year,
    COALESCE(pi.pak_india_fat, 0)                     AS pakistan_india_fatalities,
    COALESCE(ur.ukraine_russia_fat, 0)                AS ukraine_russia_fatalities
FROM (SELECT DISTINCT year FROM pak_india_events WHERE year >= 2022
      UNION SELECT DISTINCT year FROM ukr_russia_events) y
LEFT JOIN (
    SELECT year, SUM(total_fatalities) AS pak_india_fat
    FROM pak_india_events GROUP BY year
) pi ON y.year = pi.year
LEFT JOIN (
    SELECT year, SUM(total_fatalities) AS ukraine_russia_fat
    FROM ukr_russia_events GROUP BY year
) ur ON y.year = ur.year
ORDER BY y.year;
