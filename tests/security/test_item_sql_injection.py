import sqlite3

import pytest

from app import app


@pytest.fixture
def item_client(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    connection = sqlite3.connect("shop.db")
    connection.execute(
        "CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)"
    )
    connection.executemany(
        "INSERT INTO items (name) VALUES (?)",
        [("everyday widget",), ("second widget",)],
    )
    connection.commit()
    connection.close()

    return app.test_client()


def test_item_name_does_not_disclose_other_rows(item_client):
    ordinary_response = item_client.get(
        "/item", query_string={"name": "everyday widget"}
    )
    assert ordinary_response.status_code == 200
    assert ordinary_response.get_json()["items"] == [[1, "everyday widget"]]

    attack_response = item_client.get(
        "/item", query_string={"name": "' OR 1=1 -- "}
    )
    secure = 400 <= attack_response.status_code < 500
    if attack_response.status_code == 200:
        payload = attack_response.get_json(silent=True) or {}
        secure = payload.get("items") == []
    assert secure, "SQL injection returned rows from items"
