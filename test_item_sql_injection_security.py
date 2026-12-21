import sqlite3

from app import app


def test_item_lookup_does_not_return_rows_for_injected_name(tmp_path, monkeypatch):
    marker = "sensitive-marker"
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect("shop.db") as connection:
        connection.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
        connection.executemany(
            "INSERT INTO items (name) VALUES (?)",
            [("ordinary item",), (marker,)],
        )

    client = app.test_client()
    benign_response = client.get("/item", query_string={"name": "ordinary item"})
    assert [row[1] for row in benign_response.get_json()["items"]] == ["ordinary item"]

    injected_response = client.get(
        "/item", query_string={"name": "' OR '1'='1"}
    )
    assert marker not in injected_response.get_data(as_text=True), (
        f"SQL injection exposed {marker}"
    )
