import sqlite3

from app import app


def test_stock_shelf_is_treated_as_data(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute("CREATE TABLE stock (id INTEGER, count INTEGER, shelf TEXT)")
        conn.executemany(
            "INSERT INTO stock (id, count, shelf) VALUES (?, ?, ?)",
            [(1, 7, "main"), (2, 11, "back")],
        )

    client = app.test_client()

    ordinary = client.get("/stock", query_string={"shelf": "main"})
    assert ordinary.status_code == 200
    assert ordinary.json == {"stock": [[1, 7]]}

    injected = client.get("/stock", query_string={"shelf": "' OR '1'='1"})
    assert injected.json == {"stock": []}, "injected shelf must not return stock rows"
