import sqlite3
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import build_db  # noqa: E402


@pytest.fixture(scope="module")
def conn(tmp_path_factory):
    return build_db.build(tmp_path_factory.mktemp("db") / "test.db")


def test_all_queries_run(conn):
    queries = build_db.load_queries(build_db.SQL / "queries.sql")
    assert len(queries) == 6
    for sql in queries.values():
        pd.read_sql_query(sql, conn, params={"tracking_number": "TT0000000001", "as_of": build_db.AS_OF})


def test_every_shipment_has_a_status(conn):
    shipments = conn.execute("SELECT COUNT(*) FROM shipment").fetchone()[0]
    statuses = conn.execute("SELECT COUNT(*) FROM v_current_status").fetchone()[0]
    assert shipments == statuses == 3000


def test_events_are_in_time_order(conn):
    bad = conn.execute("""
        SELECT COUNT(*) FROM tracking_event a JOIN tracking_event b
          ON a.shipment_id = b.shipment_id AND b.event_id > a.event_id
        WHERE b.event_time < a.event_time""").fetchone()[0]
    assert bad == 0


def test_foreign_key_is_enforced(conn):
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO tracking_event (shipment_id, event_code, event_time) "
                     "VALUES (1, 'NOT_A_CODE', '2024-06-01 10:00:00')")


def test_weight_check_constraint(conn):
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO shipment (tracking_number, customer_id, origin_depot_id, dest_depot_id,"
                     " service_code, weight_kg, dest_postcode, booked_at)"
                     " VALUES ('X1', 1, 1, 2, 'NEXT_DAY', 99, 'AB1 1AA', '2024-01-01')")


def test_trigger_blocks_event_before_booking(conn):
    with pytest.raises(sqlite3.IntegrityError, match="before the shipment was booked"):
        conn.execute("INSERT INTO tracking_event (shipment_id, event_code, event_time) "
                     "VALUES (1, 'COLLECTED', '2000-01-01 00:00:00')")


def test_on_time_rate_is_a_percentage(conn):
    df = pd.read_sql_query(build_db.load_queries(build_db.SQL / "queries.sql")["on_time_by_service"], conn)
    assert df["on_time_pct"].between(0, 100).all()
