import sqlite3

from app import app


def test_item_name_cannot_return_every_item(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as database:
        database.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
        database.executemany(
            "INSERT INTO items (name) VALUES (?)",
            [("visible-item",), ("private-item",)],
        )

    with app.test_client() as client:
        benign_response = client.get("/item", query_string={"name": "visible-item"})
        assert benign_response.get_json() == {"items": [[1, "visible-item"]]}

        attack_response = client.get(
            "/item", query_string={"name": "' OR '1'='1"}
        )
        assert b"visible-item" not in attack_response.data and b"private-item" not in (
            attack_response.data
        ), "injected name request exposed item names"
