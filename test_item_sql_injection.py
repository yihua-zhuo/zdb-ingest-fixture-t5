import sqlite3

import pytest

from app import app


@pytest.mark.parametrize("route", ["/item", "/item2"])
def test_item_lookup_does_not_return_nonmatching_rows(route, tmp_path, monkeypatch):
    database = tmp_path / "shop.db"
    with sqlite3.connect(database) as connection:
        connection.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
        connection.executemany(
            "INSERT INTO items (name) VALUES (?)",
            [("apple",), ("catalog-marker",)],
        )

    monkeypatch.chdir(tmp_path)
    client = app.test_client()

    ordinary = client.get(route, query_string={"name": "apple"})
    assert ordinary.json["items"] == [[1, "apple"]]

    attack = client.get(route, query_string={"name": "no-match' OR '1'='1"})
    assert attack.json["items"] == [], f"{route} leaked rows for a nonmatching name"
