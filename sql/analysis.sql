-- analysis.sql
-- Analytical queries answering the project's core question:
--   "Where and when should OPPAL deploy its limited volunteer watch-nights
--    to prevent the most wolf attacks on alpine flocks?"
--
-- Run any block against data/processed/oppal.db, e.g.:
--   sqlite3 data/processed/oppal.db < sql/analysis.sql

-- =====================================================================
-- Q1. Wolf presence by canton (hard facts only), with national share
-- =====================================================================
WITH wolf_facts AS (
    SELECT canton, COUNT(*) AS records
    FROM observations
    WHERE species = 'Wolf' AND scalp_category = 1     -- SCALP 1 = confirmed hard fact
    GROUP BY canton
)
SELECT
    canton,
    records,
    ROUND(100.0 * records / SUM(records) OVER (), 1) AS pct_of_national,
    RANK() OVER (ORDER BY records DESC)               AS presence_rank
FROM wolf_facts
ORDER BY records DESC;

-- =====================================================================
-- Q2. Seasonality of livestock kills (which months need watch-nights)
-- =====================================================================
SELECT
    month,
    COUNT(*)                                                   AS kill_events,
    SUM(n_individuals)                                         AS wolves_involved,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)         AS pct_of_year
FROM observations
WHERE species = 'Wolf' AND observation_type = 'livestock_kill'
GROUP BY month
ORDER BY month;

-- =====================================================================
-- Q3. Wolf expansion over time (year-over-year growth in confirmed records)
-- =====================================================================
WITH yearly AS (
    SELECT year, COUNT(*) AS records
    FROM observations
    WHERE species = 'Wolf' AND scalp_category IN (1, 2)
    GROUP BY year
)
SELECT
    year,
    records,
    records - LAG(records) OVER (ORDER BY year)               AS yoy_change,
    ROUND(100.0 * (records - LAG(records) OVER (ORDER BY year))
          / LAG(records) OVER (ORDER BY year), 1)             AS yoy_pct
FROM yearly
ORDER BY year;

-- =====================================================================
-- Q4. DEPLOYMENT PRIORITY SCORE  (the actionable deliverable)
-- Combine, per canton:
--   * wolf pressure   = confirmed wolf records (presence + kills)
--   * exposure        = animals on pastures that currently have NO watchman
-- into a 0-100 priority score, ranked. High score = send volunteers here first.
-- =====================================================================
WITH wolf_pressure AS (
    SELECT canton,
           SUM(CASE WHEN observation_type = 'livestock_kill' THEN 3 ELSE 1 END)
               AS pressure          -- kills weighted 3x vs other confirmed records
    FROM observations
    WHERE species = 'Wolf' AND scalp_category IN (1, 2)
    GROUP BY canton
),
exposure AS (
    SELECT canton,
           SUM(n_animals)                                          AS animals_total,
           SUM(CASE WHEN herd_protection IN ('none', 'fence')
                    THEN n_animals ELSE 0 END)                     AS animals_unprotected,
           COUNT(*)                                                AS pasture_count
    FROM pastures
    GROUP BY canton
),
joined AS (
    SELECT
        e.canton,
        COALESCE(w.pressure, 0)              AS wolf_pressure,
        e.pasture_count,
        e.animals_unprotected
    FROM exposure e
    LEFT JOIN wolf_pressure w ON w.canton = e.canton
),
scored AS (
    SELECT
        canton,
        wolf_pressure,
        pasture_count,
        animals_unprotected,
        -- min-max normalise each driver to 0-1, then blend 60/40
        1.0 * (wolf_pressure - MIN(wolf_pressure) OVER ())
            / NULLIF(MAX(wolf_pressure) OVER () - MIN(wolf_pressure) OVER (), 0) AS n_pressure,
        1.0 * (animals_unprotected - MIN(animals_unprotected) OVER ())
            / NULLIF(MAX(animals_unprotected) OVER () - MIN(animals_unprotected) OVER (), 0) AS n_exposure
    FROM joined
)
SELECT
    canton,
    wolf_pressure,
    pasture_count,
    animals_unprotected,
    ROUND(100 * (0.6 * COALESCE(n_pressure, 0)
               + 0.4 * COALESCE(n_exposure, 0)), 1)            AS priority_score,
    RANK() OVER (ORDER BY (0.6 * COALESCE(n_pressure, 0)
                         + 0.4 * COALESCE(n_exposure, 0)) DESC) AS priority_rank
FROM scored
ORDER BY priority_score DESC;

-- =====================================================================
-- Q5. Does protection work? Kill exposure by herd-protection level.
-- (Rough effectiveness signal: share of animals on pastures of each type
--  in cantons carrying meaningful wolf pressure.)
-- =====================================================================
SELECT
    p.herd_protection,
    COUNT(*)                              AS pastures,
    SUM(p.n_animals)                      AS animals,
    ROUND(AVG(p.n_animals), 0)            AS avg_herd_size
FROM pastures p
GROUP BY p.herd_protection
ORDER BY animals DESC;
