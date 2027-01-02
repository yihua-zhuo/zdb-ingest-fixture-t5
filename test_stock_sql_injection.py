import sqlite3

from app import app


def test_stock_shelf_input_cannot_return_other_shelves(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute("CREATE TABLE stock (id INTEGER, count INTEGER, shelf TEXT)")
        conn.executemany(
            "INSERT INTO stock (id, count, shelf) VALUES (?, ?, ?)",
            [(1, 7, "A1"), (2, 11, "B2")],
        )

    with app.test_client() as client:
        ordinary = client.get("/stock", query_string={"shelf": "A1"})
        assert ordinary.status_code == 200
        assert ordinary.get_json()["stock"] == [[1, 7]]

        attack = client.get(
            "/stock", query_string={"shelf": "missing' OR '1'='1"}
        )
        assert attack.status_code == 200
        assert attack.get_json()["stock"] == [], (
            "SQL injection altered the shelf lookup result"
        )
