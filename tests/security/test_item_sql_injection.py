import sqlite3

import pytest

from app import app


@pytest.mark.parametrize("route", ["/item", "/item2"])
def test_item_lookup_does_not_disclose_unmatched_items(route, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as connection:
        connection.execute("CREATE TABLE items (id INTEGER, name TEXT)")
        connection.executemany(
            "INSERT INTO items (id, name) VALUES (?, ?)",
            [(1, "widget"), (2, "other")],
        )

    client = app.test_client()
    benign_response = client.get(route, query_string={"name": "widget"})
    assert benign_response.status_code == 200
    assert benign_response.get_json()["items"] == [[1, "widget"]]

    attack_response = client.get(route, query_string={"name": "' OR '1'='1"})
    assert attack_response.status_code < 500
    if attack_response.status_code == 200:
        assert attack_response.get_json()["items"] == [], (
            "injected item name disclosed unrelated items"
        )
