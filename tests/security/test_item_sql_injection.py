import sqlite3

from app import app


def test_item_name_cannot_change_lookup_predicate(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    connection = sqlite3.connect("shop.db")
    connection.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
    connection.executemany(
        "INSERT INTO items (name) VALUES (?)",
        [("mug",), ("unrequested item",)],
    )
    connection.commit()
    connection.close()

    client = app.test_client()

    ordinary_response = client.get("/item", query_string={"name": "mug"})
    assert ordinary_response.status_code == 200
    assert ordinary_response.get_json()["items"] == [[1, "mug"]]

    attack_response = client.get(
        "/item", query_string={"name": "absent' OR 1=1 -- "}
    )
    assert attack_response.get_json()["items"] == [], (
        "SQL predicate injection returned rows outside the requested exact-name match"
    )
