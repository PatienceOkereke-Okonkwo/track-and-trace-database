# Track-and-Trace Database

![tests](https://github.com/YOUR-GITHUB-USERNAME/track-and-trace-database/actions/workflows/tests.yml/badge.svg)
![SQLite](https://img.shields.io/badge/SQL-SQLite-blue)
![Python](https://img.shields.io/badge/Python-3.11-blue)

A relational database for tracking parcels from booking to delivery, with reporting
queries for operations managers. It is a public, rebuilt version of the
**live-client track-and-trace database project** I worked on during my MSc Business
Analytics at Robert Gordon University, where I led stakeholder management and
requirements analysis.

> The client's real data and design are confidential. This repo uses a fresh design
> and **synthetic data** (3,000 parcels, 6 Scottish depots).

## Data model

```mermaid
erDiagram
    CUSTOMER ||--o{ SHIPMENT : books
    DEPOT ||--o{ SHIPMENT : "origin / destination"
    SERVICE_LEVEL ||--o{ SHIPMENT : "promised days"
    SHIPMENT ||--o{ TRACKING_EVENT : has
    EVENT_TYPE ||--o{ TRACKING_EVENT : classifies
    DEPOT ||--o{ DRIVER : employs
    DRIVER ||--o{ TRACKING_EVENT : records
    DEPOT ||--o{ TRACKING_EVENT : "happens at"

    SHIPMENT {
        int shipment_id PK
        text tracking_number UK
        int customer_id FK
        text service_code FK
        real weight_kg
        text booked_at
    }
    TRACKING_EVENT {
        int event_id PK
        int shipment_id FK
        text event_code FK
        int depot_id FK
        int driver_id FK
        text event_time
    }
```

Design choices:
- **Third normal form (3NF)**: no repeated data; status names and SLA days live in lookup tables.
- **Event log** instead of a single "status" column, so the full history is kept and auditable.
- **Rules in the database**: foreign keys, `CHECK` constraints (e.g. weight 0 to 30 kg) and a
  trigger that blocks events dated before the parcel was booked.
- **Indexes** on the most common lookups (parcel history, customer's parcels).

## Reports

| Query | Business question |
|---|---|
| `where_is_my_parcel` | Full history of one parcel (customer tracking page) |
| `status_summary` | How many parcels are at each stage now? |
| `on_time_by_service` | Are we keeping our Next Day / Two Day / Standard promises? |
| `on_time_by_depot` | Which delivery depots are late? |
| `failed_attempts_by_driver` | Which drivers need support? |
| `stuck_parcels` | Which parcels have had no update for 3+ days? |

Example results (synthetic data):

| Service | Delivered | On time |
|---|---|---|
| NEXT_DAY | 914 | 85.3% |
| TWO_DAY | 842 | 94.5% |
| STANDARD | 1,159 | 99.8% |

Inverness had the lowest on-time rate, which matches the longer travel distance
built into the data. Full outputs: [`outputs/report.md`](outputs/report.md).

## How to run

```bash
pip install -r requirements.txt
python src/build_db.py                      # build track_trace.db and reports
python src/build_db.py --track TT0000000007 # look up one parcel
pytest
```

You can open `track_trace.db` in [DB Browser for SQLite](https://sqlitebrowser.org/) to explore it.

## Files

```
sql/schema.sql    tables, constraints, indexes, trigger
sql/views.sql     current status and delivery performance views
sql/queries.sql   reporting queries
src/build_db.py   builds the database, loads synthetic data, runs reports
tests/            7 tests (constraints, trigger, every query)
```

## Author

**Patience Okereke-Okonkwo**, MSc Business Analytics (Robert Gordon University)
