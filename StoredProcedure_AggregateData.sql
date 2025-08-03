-- Drop existing procedure if it exists
IF OBJECT_ID('sp_GenerateDailySummary', 'P') IS NOT NULL
    DROP PROCEDURE sp_GenerateDailySummary;
GO

CREATE PROCEDURE sp_GenerateDailySummary
AS
BEGIN
    SET NOCOUNT ON;

    -- Step 1: Aggregate HealthRecords

    -- BodyMass: average weight per day
    SELECT
        CAST(start_time AS DATE) AS date,
        AVG(value) AS weight
    INTO #BodyMassDaily
    FROM HealthRecords
    WHERE record_type = 'BodyMass'
    GROUP BY CAST(start_time AS DATE);

    -- ActiveEnergyBurned: total active energy burned per day
    SELECT
        CAST(start_time AS DATE) AS date,
        SUM(value) AS active_energy_kcal
    INTO #ActiveEnergyDaily
    FROM HealthRecords
    WHERE record_type = 'ActiveEnergyBurned'
    GROUP BY CAST(start_time AS DATE);

    -- BasalEnergyBurned: total basal energy burned per day
    SELECT
        CAST(start_time AS DATE) AS date,
        SUM(value) AS basal_energy_kcal
    INTO #BasalEnergyDaily
    FROM HealthRecords
    WHERE record_type = 'BasalEnergyBurned'
    GROUP BY CAST(start_time AS DATE);

    -- StepCount: total steps per day
    SELECT
        CAST(start_time AS DATE) AS date,
        SUM(value) AS steps
    INTO #StepCountDaily
    FROM HealthRecords
    WHERE record_type = 'StepCount'
    GROUP BY CAST(start_time AS DATE);

    -- HeartRate: average heart rate per day
    SELECT
        CAST(start_time AS DATE) AS date,
        AVG(value) AS avg_heart_rate
    INTO #HeartRateDaily
    FROM HealthRecords
    WHERE record_type = 'HeartRate'
    GROUP BY CAST(start_time AS DATE);

    -- DistanceWalkingRunning: total distance walked/running per day
    SELECT
        CAST(start_time AS DATE) AS date,
        SUM(value) AS distance_km
    INTO #DistanceDaily
    FROM HealthRecords
    WHERE record_type = 'DistanceWalkingRunning'
    GROUP BY CAST(start_time AS DATE);

    -- Merge all HealthRecords daily aggregates
    SELECT
        COALESCE(b.date, ae.date, be.date, s.date, hr.date, d.date) AS date,
        b.weight,
        ae.active_energy_kcal,
        be.basal_energy_kcal,
        s.steps,
        hr.avg_heart_rate,
        d.distance_km
    INTO #RecordsDaily
    FROM #BodyMassDaily b
    FULL OUTER JOIN #ActiveEnergyDaily ae ON b.date = ae.date
    FULL OUTER JOIN #BasalEnergyDaily be ON COALESCE(b.date, ae.date) = be.date
    FULL OUTER JOIN #StepCountDaily s ON COALESCE(b.date, ae.date, be.date) = s.date
    FULL OUTER JOIN #HeartRateDaily hr ON COALESCE(b.date, ae.date, be.date, s.date) = hr.date
    FULL OUTER JOIN #DistanceDaily d ON COALESCE(b.date, ae.date, be.date, s.date, hr.date) = d.date;

    -- Step 2: Aggregate WorkoutRecords
    SELECT
        CAST(start_time AS DATE) AS date,
        SUM(active_energy_Cal) AS total_workout_energy_kcal,
        AVG(avg_heart_rate) AS avg_workout_heart_rate
    INTO #WorkoutsDaily
    FROM WorkoutRecords
    GROUP BY CAST(start_time AS DATE);

    -- Step 3: Aggregate FoodRecords
    SELECT
        CAST(date AS DATE) AS date,
        SUM(calories) AS total_calories_in
    INTO #FoodDaily
    FROM FoodRecords
    GROUP BY CAST(date AS DATE);

    -- Step 4: Get full date range
    DECLARE @min_date DATE = (
        SELECT MIN(MIN_DATE) FROM (
            SELECT MIN(date) AS MIN_DATE FROM #RecordsDaily
            UNION ALL
            SELECT MIN(date) FROM #WorkoutsDaily
            UNION ALL
            SELECT MIN(date) FROM #FoodDaily
        ) AS t
    );

    DECLARE @max_date DATE = (
        SELECT MAX(MAX_DATE) FROM (
            SELECT MAX(date) AS MAX_DATE FROM #RecordsDaily
            UNION ALL
            SELECT MAX(date) FROM #WorkoutsDaily
            UNION ALL
            SELECT MAX(date) FROM #FoodDaily
        ) AS t
    );

    -- Generate calendar table
    WITH Calendar AS (
        SELECT @min_date AS date
        UNION ALL
        SELECT DATEADD(DAY, 1, date)
        FROM Calendar
        WHERE date < @max_date
    )

    -- Step 5: Merge all daily summaries
    SELECT
        c.date,
        rd.weight,
        rd.active_energy_kcal,
        rd.basal_energy_kcal,
        rd.steps,
        rd.avg_heart_rate,
        rd.distance_km,
        wd.total_workout_energy_kcal,
        wd.avg_workout_heart_rate,
        fd.total_calories_in
    INTO #DailySummary
    FROM Calendar c
    LEFT JOIN #RecordsDaily rd ON c.date = rd.date
    LEFT JOIN #WorkoutsDaily wd ON c.date = wd.date
    LEFT JOIN #FoodDaily fd ON c.date = fd.date
    OPTION (MAXRECURSION 0);

    -- Optional: Save result to permanent table
    IF OBJECT_ID('DailySummary', 'U') IS NOT NULL
        DROP TABLE DailySummary;

    SELECT * INTO DailySummary FROM #DailySummary;

    -- Return result
    SELECT * FROM #DailySummary ORDER BY date;
END;
GO
