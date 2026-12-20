import sqlite3

import pytest

from app import app


@pytest.mark.parametrize("route", ["/item", "/item2"])
def test_item_name_cannot_change_the_query_predicate(route, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as connection:
        connection.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
        connection.executemany(
            "INSERT INTO items (name) VALUES (?)",
            [("Ada",), ("Grace",)],
        )

    response = app.test_client().get(route, query_string={"name": "' OR 'x'='x"})

    assert response.status_code == 200
    assert response.get_json()["items"] == [], (
        "SQL predicate must remain constrained to the requested name"
    )
