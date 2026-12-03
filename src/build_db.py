"""Build the track-and-trace SQLite database, load SYNTHETIC data and run the reports.

Usage:
    python src/build_db.py               # creates track_trace.db and outputs/
    python src/build_db.py --track TT0000000001   # show one parcel's history
"""
from __future__ import annotations

import argparse
import random
import re
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SQL = ROOT / "sql"
DB_PATH = ROOT / "track_trace.db"
OUT = ROOT / "outputs"
AS_OF = "2024-07-01 00:00:00"

DEPOTS = [("Aberdeen Hub", "Aberdeen", "AB12 3LF"), ("Dundee Depot", "Dundee", "DD2 4UB"),
          ("Edinburgh Hub", "Edinburgh", "EH12 9DQ"), ("Glasgow Hub", "Glasgow", "G52 4XZ"),
          ("Inverness Depot", "Inverness", "IV2 3ED"), ("Perth Depot", "Perth", "PH1 3EE")]
SERVICES = [("NEXT_DAY", "Next working day", 1), ("TWO_DAY", "Two day", 2), ("STANDARD", "Standard", 4)]
EVENTS = [("BOOKED", "Shipment booked", 1, 0), ("COLLECTED", "Collected from sender", 2, 0),
          ("AT_ORIGIN_DEPOT", "Arrived at origin depot", 3, 0), ("IN_TRANSIT", "In transit", 4, 0),
          ("AT_DEST_DEPOT", "Arrived at delivery depot", 5, 0),
          ("OUT_FOR_DELIVERY", "Out for delivery", 6, 0), ("FAILED_ATTEMPT", "Delivery attempted, no one home", 7, 0),
          ("DELIVERED", "Delivered", 8, 1), ("RETURNED", "Returned to sender", 9, 1)]
FIRST = ["Aisha", "Callum", "Chidi", "Eilidh", "Fraser", "Grace", "Hamish", "Ifeoma", "Isla", "Kemi",
         "Lewis", "Mairi", "Ngozi", "Olu", "Priya", "Rory", "Skye", "Tunde", "Zara", "Euan"]
LAST = ["Campbell", "Okafor", "MacLeod", "Adeyemi", "Stewart", "Robertson", "Bello", "Murray",
        "Patel", "Reid", "Eze", "Fraser", "Grant", "Hussain", "Ross", "Wallace"]


def load_queries(path: Path) -> dict[str, str]:
    """Split queries.sql on '-- name:' markers."""
    parts = re.split(r"^-- name:\s*(\w+)\s*$", path.read_text(), flags=re.M)
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}


def create(conn: sqlite3.Connection) -> None:
    conn.executescript((SQL / "schema.sql").read_text())
    conn.executescript((SQL / "views.sql").read_text())


def seed(conn: sqlite3.Connection, n_shipments: int = 3000, seed: int = 3) -> None:
    rnd = random.Random(seed)
    conn.executemany("INSERT INTO depot (depot_name, city, postcode) VALUES (?,?,?)", DEPOTS)
    conn.executemany("INSERT INTO service_level VALUES (?,?,?)", SERVICES)
    conn.executemany("INSERT INTO event_type VALUES (?,?,?,?)", EVENTS)

    customers = []
    for i in range(1, 301):
        name = f"{rnd.choice(FIRST)} {rnd.choice(LAST)}"
        customers.append((name, f"customer{i}@example.com", f"07{rnd.randint(100000000, 999999999)}"))
    conn.executemany("INSERT INTO customer (full_name, email, phone) VALUES (?,?,?)", customers)

    drivers = [(f"{rnd.choice(FIRST)} {rnd.choice(LAST)}", (i % 6) + 1) for i in range(30)]
    conn.executemany("INSERT INTO driver (full_name, depot_id) VALUES (?,?)", drivers)
    weak_drivers = {3, 9, 17}  # these drivers fail more deliveries
    drivers_by_depot = {d: [i + 1 for i in range(30) if (i % 6) + 1 == d] for d in range(1, 7)}

    start = datetime(2024, 1, 1, 8, 0)
    for s in range(1, n_shipments + 1):
        booked = start + timedelta(minutes=rnd.randint(0, 175 * 24 * 60))
        origin, dest = rnd.randint(1, 6), rnd.randint(1, 6)
        service = rnd.choices(["NEXT_DAY", "TWO_DAY", "STANDARD"], [0.3, 0.3, 0.4])[0]
        conn.execute(
            "INSERT INTO shipment (tracking_number, customer_id, origin_depot_id, dest_depot_id, service_code,"
            " weight_kg, dest_postcode, booked_at) VALUES (?,?,?,?,?,?,?,?)",
            (f"TT{s:010d}", rnd.randint(1, 300), origin, dest, service,
             round(rnd.uniform(0.2, 25), 2), DEPOTS[dest - 1][2], booked.strftime("%Y-%m-%d %H:%M:%S")))

        # Build the journey. Long-distance (to/from Inverness or Aberdeen) and month-end are slower.
        slow = 1 + 0.5 * (5 in (origin, dest)) + 0.3 * (booked.day > 24)
        t = booked
        events = [("BOOKED", origin, None, t)]
        steps = [("COLLECTED", origin, 3), ("AT_ORIGIN_DEPOT", origin, 4),
                 ("IN_TRANSIT", None, 6 * slow), ("AT_DEST_DEPOT", dest, 10 * slow),
                 ("OUT_FOR_DELIVERY", dest, 8)]
        stuck_at = rnd.randint(1, 5) if (rnd.random() < 0.03 and booked < datetime(2024, 6, 20)) else None
        for i, (code, depot, hours) in enumerate(steps, start=1):
            if stuck_at == i:
                break
            t += timedelta(hours=rnd.uniform(0.5, 1.5) * hours * {"STANDARD": 1.6, "TWO_DAY": 1.0, "NEXT_DAY": 0.6}[service])
            events.append((code, depot, None, t))
        if stuck_at is None:
            driver = rnd.choice(drivers_by_depot[dest])
            fail_p = 0.25 if driver in weak_drivers else 0.07
            attempts = 0
            while rnd.random() < fail_p and attempts < 2:
                attempts += 1
                t += timedelta(hours=rnd.uniform(1, 6))
                events.append(("FAILED_ATTEMPT", dest, driver, t))
                t += timedelta(hours=rnd.uniform(16, 22))
                events.append(("OUT_FOR_DELIVERY", dest, driver, t))
            t += timedelta(hours=rnd.uniform(1, 6))
            final = "RETURNED" if attempts == 2 and rnd.random() < 0.5 else "DELIVERED"
            events.append((final, dest, driver, t))

        conn.executemany(
            "INSERT INTO tracking_event (shipment_id, event_code, depot_id, driver_id, event_time)"
            " VALUES (?,?,?,?,?)",
            [(s, code, depot, drv, ts.strftime("%Y-%m-%d %H:%M:%S")) for code, depot, drv, ts in events])
    conn.commit()


def build(db_path: Path = DB_PATH) -> sqlite3.Connection:
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    create(conn)
    seed(conn)
    return conn


def run_reports(conn: sqlite3.Connection) -> dict[str, pd.DataFrame]:
    OUT.mkdir(exist_ok=True)
    queries = load_queries(SQL / "queries.sql")
    params = {"tracking_number": "TT0000000001", "as_of": AS_OF}
    results = {}
    md = ["# Track-and-trace report (synthetic data)\n"]
    for name, sql in queries.items():
        df = pd.read_sql_query(sql, conn, params=params)
        results[name] = df
        df.to_csv(OUT / f"{name}.csv", index=False)
        md += [f"## {name.replace('_', ' ').capitalize()}\n", df.head(10).to_markdown(index=False), ""]
    (OUT / "report.md").write_text("\n".join(md))
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--track", help="tracking number to look up")
    args = parser.parse_args()
    conn = build()
    if args.track:
        sql = load_queries(SQL / "queries.sql")["where_is_my_parcel"]
        print(pd.read_sql_query(sql, conn, params={"tracking_number": args.track}).to_string(index=False))
    else:
        res = run_reports(conn)
        for key in ("status_summary", "on_time_by_service", "on_time_by_depot"):
            print(f"\n{key}\n{res[key].to_string(index=False)}")
        print(f"\nDatabase: {DB_PATH}\nReports: {OUT}")
