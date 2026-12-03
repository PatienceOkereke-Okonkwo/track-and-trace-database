-- Track-and-trace database for a parcel delivery business.
-- Normalised to third normal form (3NF). SQLite dialect.

PRAGMA foreign_keys = ON;

CREATE TABLE depot (
    depot_id      INTEGER PRIMARY KEY,
    depot_name    TEXT NOT NULL UNIQUE,
    city          TEXT NOT NULL,
    postcode      TEXT NOT NULL
);

CREATE TABLE customer (
    customer_id   INTEGER PRIMARY KEY,
    full_name     TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE CHECK (email LIKE '%_@_%._%'),
    phone         TEXT,
    created_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE driver (
    driver_id     INTEGER PRIMARY KEY,
    full_name     TEXT NOT NULL,
    depot_id      INTEGER NOT NULL REFERENCES depot(depot_id),
    active        INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0, 1))
);

CREATE TABLE service_level (
    service_code  TEXT PRIMARY KEY,                 -- e.g. NEXT_DAY
    description   TEXT NOT NULL,
    promised_days INTEGER NOT NULL CHECK (promised_days > 0)
);

CREATE TABLE shipment (
    shipment_id     INTEGER PRIMARY KEY,
    tracking_number TEXT NOT NULL UNIQUE,
    customer_id     INTEGER NOT NULL REFERENCES customer(customer_id),
    origin_depot_id INTEGER NOT NULL REFERENCES depot(depot_id),
    dest_depot_id   INTEGER NOT NULL REFERENCES depot(depot_id),
    service_code    TEXT NOT NULL REFERENCES service_level(service_code),
    weight_kg       REAL NOT NULL CHECK (weight_kg > 0 AND weight_kg <= 30),
    dest_postcode   TEXT NOT NULL,
    booked_at       TEXT NOT NULL
);

CREATE TABLE event_type (
    event_code    TEXT PRIMARY KEY,                 -- e.g. COLLECTED
    description   TEXT NOT NULL,
    step_order    INTEGER NOT NULL,
    is_final      INTEGER NOT NULL DEFAULT 0 CHECK (is_final IN (0, 1))
);

CREATE TABLE tracking_event (
    event_id      INTEGER PRIMARY KEY,
    shipment_id   INTEGER NOT NULL REFERENCES shipment(shipment_id),
    event_code    TEXT NOT NULL REFERENCES event_type(event_code),
    depot_id      INTEGER REFERENCES depot(depot_id),
    driver_id     INTEGER REFERENCES driver(driver_id),
    event_time    TEXT NOT NULL,
    note          TEXT
);

-- Indexes for the most common lookups.
CREATE INDEX idx_event_shipment_time ON tracking_event (shipment_id, event_time);
CREATE INDEX idx_shipment_customer ON shipment (customer_id);

-- Stop events being logged before the parcel was booked.
CREATE TRIGGER trg_event_after_booking
BEFORE INSERT ON tracking_event
WHEN NEW.event_time < (SELECT booked_at FROM shipment WHERE shipment_id = NEW.shipment_id)
BEGIN
    SELECT RAISE(ABORT, 'Event time is before the shipment was booked');
END;
