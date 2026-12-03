-- Reusable views for reporting.

-- Latest status of every shipment.
CREATE VIEW v_current_status AS
WITH ranked AS (
    SELECT te.*, ROW_NUMBER() OVER (PARTITION BY te.shipment_id
                                    ORDER BY te.event_time DESC, te.event_id DESC) AS rn
    FROM tracking_event te
)
SELECT s.shipment_id, s.tracking_number, s.service_code, s.booked_at,
       r.event_code AS current_status, r.event_time AS status_time, d.depot_name AS last_depot
FROM shipment s
JOIN ranked r ON r.shipment_id = s.shipment_id AND r.rn = 1
LEFT JOIN depot d ON d.depot_id = r.depot_id;

-- Delivered shipments with promised vs actual days.
CREATE VIEW v_delivery_performance AS
SELECT s.shipment_id, s.tracking_number, s.service_code, s.dest_depot_id,
       sl.promised_days,
       julianday(date(te.event_time)) - julianday(date(s.booked_at)) AS actual_days,
       CASE WHEN julianday(date(te.event_time)) - julianday(date(s.booked_at)) <= sl.promised_days
            THEN 1 ELSE 0 END AS on_time
FROM shipment s
JOIN service_level sl ON sl.service_code = s.service_code
JOIN tracking_event te ON te.shipment_id = s.shipment_id AND te.event_code = 'DELIVERED';
