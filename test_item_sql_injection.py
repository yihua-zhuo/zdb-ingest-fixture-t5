import sqlite3

from app import app


def test_item_name_does_not_return_other_rows(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as conn:
        conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
        conn.executemany(
            "INSERT INTO items (name) VALUES (?)",
            [("Alice",), ("SECRET_ROW_MARKER",)],
        )

    client = app.test_client()

    ordinary_response = client.get("/item", query_string={"name": "Alice"})
    assert ordinary_response.get_json()["items"] == [[1, "Alice"]]

    attack_response = client.get(
        "/item", query_string={"name": "' OR 1=1 --"}
    )
    assert attack_response.get_json()["items"] == []
