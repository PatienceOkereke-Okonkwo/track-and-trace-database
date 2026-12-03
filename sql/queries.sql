-- name: where_is_my_parcel
-- Full history of one parcel (customer-facing tracking page).
SELECT te.event_time, et.description, d.depot_name, te.note
FROM tracking_event te
JOIN shipment s     ON s.shipment_id = te.shipment_id
JOIN event_type et  ON et.event_code = te.event_code
LEFT JOIN depot d   ON d.depot_id = te.depot_id
WHERE s.tracking_number = :tracking_number
ORDER BY te.event_time;

-- name: status_summary
-- How many parcels are at each stage right now.
SELECT current_status, COUNT(*) AS parcels
FROM v_current_status
GROUP BY current_status
ORDER BY parcels DESC;

-- name: on_time_by_service
-- On-time delivery rate by service level.
SELECT service_code, COUNT(*) AS delivered,
       ROUND(100.0 * SUM(on_time) / COUNT(*), 1) AS on_time_pct,
       ROUND(AVG(actual_days), 2) AS avg_days
FROM v_delivery_performance
GROUP BY service_code
ORDER BY on_time_pct;

-- name: on_time_by_depot
-- On-time rate by destination depot (where the last mile is managed).
SELECT d.depot_name, COUNT(*) AS delivered,
       ROUND(100.0 * SUM(p.on_time) / COUNT(*), 1) AS on_time_pct
FROM v_delivery_performance p
JOIN depot d ON d.depot_id = p.dest_depot_id
GROUP BY d.depot_name
ORDER BY on_time_pct;

-- name: failed_attempts_by_driver
-- Drivers with the most failed delivery attempts.
SELECT dr.full_name AS driver, dp.depot_name, COUNT(*) AS failed_attempts
FROM tracking_event te
JOIN driver dr ON dr.driver_id = te.driver_id
JOIN depot dp  ON dp.depot_id = dr.depot_id
WHERE te.event_code = 'FAILED_ATTEMPT'
GROUP BY dr.driver_id
ORDER BY failed_attempts DESC
LIMIT 10;

-- name: stuck_parcels
-- Parcels with no update for more than 3 days that are not finished.
SELECT c.tracking_number, c.current_status, c.status_time, c.last_depot
FROM v_current_status c
JOIN event_type et ON et.event_code = c.current_status
WHERE et.is_final = 0
  AND julianday(:as_of) - julianday(c.status_time) > 3
ORDER BY c.status_time;
