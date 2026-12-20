import sqlite3

import pytest

from app import app


@pytest.mark.parametrize("path", ["/item", "/item2"])
def test_item_lookup_name_cannot_return_unmatched_rows(tmp_path, monkeypatch, path):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
        conn.executemany(
            "INSERT INTO items (name) VALUES (?)",
            [("requested-item",), ("private-marker",)],
        )

    with app.test_client() as client:
        benign = client.get(path, query_string={"name": "requested-item"})
        assert benign.status_code == 200
        assert benign.get_json()["items"] == [[1, "requested-item"]]

        attack = client.get(path, query_string={"name": "' OR '1'='1"})
        assert b"private-marker" not in attack.data, "name query exposed private-marker"
