import sqlite3

from app import app


def test_stock_shelf_value_cannot_return_other_shelves(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute(
            'CREATE TABLE stock '
            '(id INTEGER PRIMARY KEY, shelf TEXT NOT NULL, count INTEGER NOT NULL)'
        )
        conn.executemany(
            'INSERT INTO stock (id, shelf, count) VALUES (?, ?, ?)',
            [(1, 'A', 5), (2, 'B', 9)],
        )

    with app.test_client() as client:
        ordinary_response = client.get('/stock', query_string={'shelf': 'A'})
        assert ordinary_response.status_code == 200
        assert ordinary_response.get_json()['stock'] == [[1, 5]]

        attack_response = client.get(
            '/stock', query_string={'shelf': "' OR 1=1 --"}
        )
        assert (
            400 <= attack_response.status_code < 500
            or (
                attack_response.status_code == 200
                and attack_response.get_json()['stock'] == []
            )
        ), 'SQL metacharacters in the shelf value returned unrelated stock rows'
