import sqlite3

from app import app


def test_stock_shelf_is_treated_as_data(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE stock (id INTEGER, count INTEGER, shelf TEXT)')
        conn.executemany(
            'INSERT INTO stock (id, count, shelf) VALUES (?, ?, ?)',
            [(1, 7, 'A'), (2, 3, 'B')],
        )

    client = app.test_client()

    ordinary_response = client.get('/stock', query_string={'shelf': 'A'})
    assert ordinary_response.get_json()['stock'] == [[1, 7]]

    attack_response = client.get('/stock', query_string={'shelf': "' OR 1=1 --"})
    assert attack_response.get_json()['stock'] == []
