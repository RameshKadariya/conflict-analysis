-- =============================================================================
-- PROJECT 1: US-Iran-Israel Conflict Analysis — SQL Queries
-- =============================================================================
-- Author  : Ramesh Kadariya (rameshkadariya.com.np)
-- Database: SQLite (mideast_conflict.db)
-- Table   : conflict_events
-- Purpose : Analytical queries for conflict intelligence & reporting
-- =============================================================================

-- ─────────────────────────────────────────────
--  SECTION 1: OVERVIEW & SUMMARY STATISTICS
-- ─────────────────────────────────────────────

-- 1.1 Overall dataset summary
SELECT
    COUNT(*)                                        AS total_events,
    SUM(fatalities)                                 AS total_fatalities,
    SUM(civilians_killed)                           AS total_civilian_deaths,
    ROUND(100.0 * SUM(civilians_killed)
        / NULLIF(SUM(fatalities), 0), 1)            AS civilian_death_pct,
    SUM(displaced_persons)                          AS total_displaced,
    MIN(event_date)                                 AS earliest_event,
    MAX(event_date)                                 AS latest_event,
    COUNT(DISTINCT location)                        AS unique_locations,
    COUNT(DISTINCT actor1)                          AS unique_actors_primary
FROM conflict_events;


-- 1.2 Annual fatality trend with YoY change
WITH yearly AS (
    SELECT
        year,
        COUNT(*)            AS events,
        SUM(fatalities)     AS fatalities,
        SUM(civilians_killed) AS civilian_deaths,
        SUM(displaced_persons) AS displaced
    FROM conflict_events
    GROUP BY year
)
SELECT
    year,
    events,
    fatalities,
    civilian_deaths,
    displaced,
    LAG(fatalities) OVER (ORDER BY year)            AS prev_year_fatalities,
    ROUND(100.0 * (fatalities - LAG(fatalities) OVER (ORDER BY year))
        / NULLIF(LAG(fatalities) OVER (ORDER BY year), 0), 1) AS yoy_change_pct
FROM yearly
ORDER BY year;


-- ─────────────────────────────────────────────
--  SECTION 2: TEMPORAL HOTSPOT DETECTION
-- ─────────────────────────────────────────────

-- 2.1 Top 15 deadliest months
SELECT
    year_month,
    COUNT(event_id)                                 AS total_events,
    SUM(fatalities)                                 AS total_fatalities,
    SUM(civilians_killed)                           AS civilian_deaths,
    SUM(displaced_persons)                          AS displaced,
    ROUND(CAST(SUM(fatalities) AS FLOAT) / COUNT(event_id), 2)
                                                    AS avg_fatalities_per_event,
    MAX(fatalities)                                 AS single_deadliest_event
FROM conflict_events
GROUP BY year_month
ORDER BY total_fatalities DESC
LIMIT 15;


-- 2.2 Rolling 30-day event density (approximated via monthly)
SELECT
    year_month,
    SUM(COUNT(*)) OVER (
        ORDER BY year_month
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    )                                               AS rolling_3month_events,
    SUM(SUM(fatalities)) OVER (
        ORDER BY year_month
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    )                                               AS rolling_3month_fatalities
FROM conflict_events
GROUP BY year_month
ORDER BY year_month;


-- 2.3 Escalation detection: months with >2x the average monthly events
WITH monthly_avg AS (
    SELECT AVG(event_count) AS avg_events
    FROM (
        SELECT year_month, COUNT(*) AS event_count
        FROM conflict_events
        GROUP BY year_month
    )
)
SELECT
    ce.year_month,
    COUNT(*) AS events,
    SUM(ce.fatalities) AS fatalities,
    ROUND(COUNT(*) / ma.avg_events, 2) AS intensity_multiplier
FROM conflict_events ce, monthly_avg ma
GROUP BY ce.year_month, ma.avg_events
HAVING intensity_multiplier >= 1.5
ORDER BY intensity_multiplier DESC;


-- ─────────────────────────────────────────────
--  SECTION 3: ACTOR INTELLIGENCE
-- ─────────────────────────────────────────────

-- 3.1 Actor lethality ranking (minimum 10 events)
SELECT
    actor1                                          AS actor,
    COUNT(*)                                        AS events_initiated,
    SUM(fatalities)                                 AS total_fatalities_caused,
    ROUND(AVG(fatalities), 2)                       AS avg_fatalities_per_event,
    MAX(fatalities)                                 AS deadliest_single_event,
    SUM(civilians_killed)                           AS civilians_killed,
    ROUND(100.0 * SUM(civilians_killed)
        / NULLIF(SUM(fatalities), 0), 1)            AS civilian_kill_ratio_pct
FROM conflict_events
GROUP BY actor1
HAVING COUNT(*) >= 10
ORDER BY total_fatalities_caused DESC
LIMIT 20;


-- 3.2 Most common actor confrontation pairs
SELECT
    actor1,
    actor2,
    COUNT(*)                                        AS incidents,
    SUM(fatalities)                                 AS total_fatalities,
    ROUND(AVG(fatalities), 2)                       AS avg_fatalities,
    COUNT(DISTINCT location)                        AS theaters_of_conflict
FROM conflict_events
GROUP BY actor1, actor2
HAVING COUNT(*) >= 5
ORDER BY incidents DESC
LIMIT 20;


-- 3.3 Actor activity by year (trend)
SELECT
    actor1                                          AS actor,
    year,
    COUNT(*)                                        AS events,
    SUM(fatalities)                                 AS fatalities
FROM conflict_events
GROUP BY actor1, year
ORDER BY actor1, year;


-- ─────────────────────────────────────────────
--  SECTION 4: GEOGRAPHIC INTELLIGENCE
-- ─────────────────────────────────────────────

-- 4.1 Conflict hotspot ranking
SELECT
    location,
    country,
    COUNT(*)                                        AS total_events,
    SUM(fatalities)                                 AS total_fatalities,
    SUM(civilians_killed)                           AS civilian_deaths,
    SUM(displaced_persons)                          AS displaced,
    MAX(fatalities)                                 AS worst_single_event,
    ROUND(AVG(fatalities), 2)                       AS avg_event_intensity,
    COUNT(DISTINCT event_type)                      AS conflict_type_diversity
FROM conflict_events
GROUP BY location, country
ORDER BY total_fatalities DESC;


-- 4.2 Country-level summary
SELECT
    country,
    COUNT(*)                                        AS events,
    SUM(fatalities)                                 AS fatalities,
    SUM(civilians_killed)                           AS civilian_deaths,
    SUM(displaced_persons)                          AS displaced,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM conflict_events), 1)
                                                    AS share_of_total_events_pct
FROM conflict_events
GROUP BY country
ORDER BY fatalities DESC;


-- 4.3 Locations with worsening trend (more fatalities in recent years)
WITH loc_year AS (
    SELECT
        location,
        year,
        SUM(fatalities) AS fatalities
    FROM conflict_events
    GROUP BY location, year
),
loc_split AS (
    SELECT
        location,
        SUM(CASE WHEN year <= 2022 THEN fatalities ELSE 0 END) AS fat_early,
        SUM(CASE WHEN year >= 2023 THEN fatalities ELSE 0 END) AS fat_recent
    FROM loc_year
    GROUP BY location
)
SELECT
    location,
    fat_early,
    fat_recent,
    fat_recent - fat_early                          AS change,
    ROUND(100.0 * (fat_recent - fat_early)
        / NULLIF(fat_early, 0), 1)                 AS pct_change
FROM loc_split
WHERE fat_early > 0 AND fat_recent > 0
ORDER BY pct_change DESC
LIMIT 10;


-- ─────────────────────────────────────────────
--  SECTION 5: EVENT TYPE & WEAPON ANALYSIS
-- ─────────────────────────────────────────────

-- 5.1 Event type impact matrix
SELECT
    event_type,
    COUNT(*)                                        AS occurrences,
    SUM(fatalities)                                 AS total_fatalities,
    ROUND(AVG(fatalities), 2)                       AS avg_fatalities,
    MAX(fatalities)                                 AS max_fatalities,
    SUM(civilians_killed)                           AS civilian_deaths,
    ROUND(100.0 * SUM(civilians_killed)
        / NULLIF(SUM(fatalities), 0), 1)            AS civilian_impact_pct,
    SUM(displaced_persons)                          AS displacement_caused
FROM conflict_events
GROUP BY event_type
ORDER BY total_fatalities DESC;


-- 5.2 Infrastructure damage by event type
SELECT
    event_type,
    infrastructure_damage,
    COUNT(*)                                        AS events,
    SUM(fatalities)                                 AS fatalities
FROM conflict_events
WHERE infrastructure_damage IS NOT NULL
GROUP BY event_type, infrastructure_damage
ORDER BY event_type, events DESC;


-- ─────────────────────────────────────────────
--  SECTION 6: DATA QUALITY & SOURCE ANALYSIS
-- ─────────────────────────────────────────────

-- 6.1 Source distribution and reliability
SELECT
    source,
    data_confidence,
    COUNT(*)                                        AS reports,
    SUM(fatalities)                                 AS fatalities_reported,
    ROUND(AVG(fatalities), 2)                       AS avg_fatalities_reported
FROM conflict_events
GROUP BY source, data_confidence
ORDER BY reports DESC;


-- 6.2 High-confidence vs low-confidence event breakdown
SELECT
    data_confidence,
    COUNT(*)                                        AS events,
    SUM(fatalities)                                 AS fatalities,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM conflict_events), 1)
                                                    AS share_pct
FROM conflict_events
GROUP BY data_confidence
ORDER BY events DESC;


-- ─────────────────────────────────────────────
--  SECTION 7: ADVANCED WINDOW FUNCTIONS
-- ─────────────────────────────────────────────

-- 7.1 Cumulative fatalities over time (running total)
SELECT
    event_date,
    fatalities,
    SUM(fatalities) OVER (ORDER BY event_date
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
                                                    AS cumulative_fatalities,
    COUNT(*) OVER (ORDER BY event_date
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
                                                    AS cumulative_events
FROM conflict_events
ORDER BY event_date;


-- 7.2 Percentile ranking of events by lethality
SELECT
    event_id,
    event_date,
    event_type,
    location,
    fatalities,
    NTILE(100) OVER (ORDER BY fatalities)           AS fatality_percentile,
    DENSE_RANK() OVER (ORDER BY fatalities DESC)    AS lethality_rank
FROM conflict_events
WHERE fatalities > 0
ORDER BY lethality_rank
LIMIT 25;


-- 7.3 Events where fatalities exceeded 2x the monthly average
WITH monthly_stats AS (
    SELECT
        year_month,
        AVG(fatalities) AS avg_monthly_fat
    FROM conflict_events
    GROUP BY year_month
)
SELECT
    e.event_id,
    e.event_date,
    e.event_type,
    e.location,
    e.fatalities,
    ROUND(m.avg_monthly_fat, 2)                     AS monthly_avg,
    ROUND(e.fatalities / NULLIF(m.avg_monthly_fat, 0), 1)
                                                    AS multiple_of_avg
FROM conflict_events e
JOIN monthly_stats m ON e.year_month = m.year_month
WHERE e.fatalities > 2 * m.avg_monthly_fat
ORDER BY multiple_of_avg DESC
LIMIT 20;
