import sqlite3

from app import app


def test_item_name_cannot_return_all_items(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as connection:
        connection.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
        connection.executemany(
            "INSERT INTO items (id, name) VALUES (?, ?)",
            [(1, "Mug"), (2, "Notebook")],
        )

    client = app.test_client()

    ordinary_response = client.get("/item", query_string={"name": "Mug"})
    assert ordinary_response.status_code == 200
    assert ordinary_response.get_json()["items"] == [[1, "Mug"]]

    attack_response = client.get(
        "/item", query_string={"name": "' OR 1=1 -- "}
    )
    assert (
        attack_response.status_code == 400
        or (
            attack_response.status_code == 200
            and attack_response.get_json()["items"] == []
        )
    ), "SQL-like name returned item rows"
