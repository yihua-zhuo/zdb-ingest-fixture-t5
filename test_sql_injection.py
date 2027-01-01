import sqlite3

import pytest

from app import app


@pytest.mark.parametrize("route", ["/item", "/item2"])
def test_item_lookup_does_not_return_other_rows_for_sql_predicate(route, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
        conn.executemany(
            "INSERT INTO items (name) VALUES (?)",
            [("Alice",), ("HiddenRow",)],
        )

    client = app.test_client()

    ordinary = client.get(route, query_string={"name": "Alice"})
    assert ordinary.status_code == 200
    assert ordinary.get_json()["items"] == [[1, "Alice"]]

    attack = client.get(route, query_string={"name": "' OR '1'='1"})
    if attack.status_code == 200:
        assert [2, "HiddenRow"] not in attack.get_json()["items"], (
            "SQL predicate returned a row outside the requested-name lookup"
        )
    else:
        assert attack.status_code >= 400
