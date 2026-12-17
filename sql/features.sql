CREATE OR REPLACE TABLE movie_weekly_features AS
WITH base AS (
    SELECT
        movie_title,
        week_num,
        CAST(week_start AS DATE) AS week_start,
        weekly_gross,
        theaters,
        LAG(weekly_gross) OVER (
            PARTITION BY movie_title
            ORDER BY week_num
        ) AS prev_week_gross,
        FIRST_VALUE(theaters) OVER (
            PARTITION BY movie_title
            ORDER BY week_num
        ) AS opening_theaters,
        SUM(weekly_gross) OVER (
            PARTITION BY movie_title
            ORDER BY week_num
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS cumulative_gross
    FROM weekly_box_office
)
SELECT
    movie_title,
    week_num,
    week_start,
    weekly_gross,
    cumulative_gross,
    theaters,
    ROUND(
        CASE
            WHEN prev_week_gross IS NOT NULL AND prev_week_gross > 0
            THEN (weekly_gross - prev_week_gross) * 100.0 / prev_week_gross
            ELSE NULL
        END,
        2
    ) AS wow_pct_change,
    ROUND(theaters * 100.0 / NULLIF(opening_theaters, 0), 2) AS theater_retention_pct,
    ROUND(weekly_gross * 1.0 / NULLIF(theaters, 0), 2) AS gross_per_theater
FROM base
ORDER BY movie_title, week_num;