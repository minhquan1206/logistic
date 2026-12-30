DROP VIEW IF EXISTS v_margin_by_booking;
CREATE VIEW v_margin_by_booking AS
WITH trip_fuel AS (
    SELECT
        trip_id,
        SUM(COALESCE(total_cost, 0)) AS fuel_cost,
        SUM(COALESCE(gallons, 0)) AS fuel_gallons
    FROM fuel_purchases_clean
    GROUP BY trip_id
),
load_cost AS (
    SELECT
        l.load_id,
        l.booking_type,
        COALESCE(l.revenue, 0) + COALESCE(l.fuel_surcharge, 0) + COALESCE(l.accessorial_charges, 0) AS total_revenue,
        COALESCE(SUM(tf.fuel_cost), 0) AS fuel_cost
    FROM loads l
    LEFT JOIN trips t ON t.load_id = l.load_id
    LEFT JOIN trip_fuel tf ON tf.trip_id = t.trip_id
    GROUP BY l.load_id, l.booking_type, l.revenue, l.fuel_surcharge, l.accessorial_charges
)
SELECT
    booking_type,
    COUNT(*) AS load_count,
    ROUND(SUM(total_revenue), 2) AS total_revenue,
    ROUND(SUM(fuel_cost), 2) AS total_fuel_cost,
    ROUND(SUM(total_revenue - fuel_cost), 2) AS gross_after_fuel,
    ROUND(100.0 * SUM(total_revenue - fuel_cost) / NULLIF(SUM(total_revenue), 0), 2) AS fuel_margin_pct
FROM load_cost
GROUP BY booking_type;

DROP VIEW IF EXISTS v_facility_detention_sla;
CREATE VIEW v_facility_detention_sla AS
SELECT
    f.facility_id,
    f.city,
    f.state,
    f.latitude_clean,
    f.longitude_clean,
    f.operating_hours_flag,
    COUNT(e.event_id) AS event_count,
    ROUND(AVG(COALESCE(e.detention_minutes, 0)), 2) AS avg_detention_mins,
    ROUND(100.0 * AVG(CASE WHEN LOWER(CAST(e.on_time_flag AS TEXT)) IN ('1', 'true', 'yes') THEN 1.0 ELSE 0.0 END), 2) AS on_time_pct
FROM facilities_clean f
LEFT JOIN delivery_events e ON e.facility_id = f.facility_id
GROUP BY f.facility_id, f.city, f.state, f.latitude_clean, f.longitude_clean, f.operating_hours_flag;

DROP VIEW IF EXISTS v_fleet_efficiency;
CREATE VIEW v_fleet_efficiency AS
WITH maint_agg AS (
    SELECT
        truck_id,
        COUNT(*) AS maint_count,
        ROUND(SUM(COALESCE(total_cost, 0)), 2) AS maint_cost,
        ROUND(SUM(COALESCE(downtime_hours, 0)), 2) AS maint_downtime_hours
    FROM maintenance_records
    GROUP BY truck_id
),
inc_agg AS (
    SELECT
        truck_id,
        COUNT(*) AS incident_count
    FROM safety_incidents
    GROUP BY truck_id
)
SELECT
    u.truck_id,
    COUNT(DISTINCT u.month) AS active_months,
    ROUND(SUM(COALESCE(u.total_miles, 0)), 1) AS total_miles,
    ROUND(SUM(COALESCE(u.total_revenue, 0)), 2) AS total_revenue,
    ROUND(AVG(COALESCE(u.average_mpg, 0)), 2) AS avg_mpg,
    ROUND(AVG(COALESCE(u.utilization_rate, 0)), 4) AS avg_utilization_rate,
    COALESCE(m.maint_count, 0) AS maint_count,
    COALESCE(m.maint_cost, 0) AS maint_cost,
    COALESCE(m.maint_downtime_hours, 0) AS maint_downtime_hours,
    COALESCE(i.incident_count, 0) AS incident_count
FROM truck_utilization_metrics u
LEFT JOIN maint_agg m ON m.truck_id = u.truck_id
LEFT JOIN inc_agg i ON i.truck_id = u.truck_id
GROUP BY u.truck_id, m.maint_count, m.maint_cost, m.maint_downtime_hours, i.incident_count;
