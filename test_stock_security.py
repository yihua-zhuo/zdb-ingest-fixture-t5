import sqlite3

from app import app


def test_stock_shelf_does_not_expand_lookup(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute("CREATE TABLE stock (id INTEGER PRIMARY KEY, shelf TEXT, count INTEGER)")
        conn.executemany(
            "INSERT INTO stock (shelf, count) VALUES (?, ?)",
            [("A1", 5), ("B2", 9)],
        )

    client = app.test_client()

    ordinary_response = client.get("/stock", query_string={"shelf": "A1"})
    assert ordinary_response.status_code == 200
    assert ordinary_response.get_json()["stock"] == [[1, 5]]

    attack_response = client.get("/stock", query_string={"shelf": "A1' OR '1'='1"})
    assert (
        attack_response.status_code == 400
        or attack_response.get_json()["stock"] == []
    ), "an injected shelf must not return stock rows from other shelves"
