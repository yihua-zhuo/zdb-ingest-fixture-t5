import sqlite3

from app import app


def test_item_name_cannot_return_other_rows(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)')
        conn.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('Widget',), ('Hidden item',)],
        )

    client = app.test_client()

    ordinary_response = client.get('/item', query_string={'name': 'Widget'})
    assert ordinary_response.status_code == 200
    assert ordinary_response.get_json()['items'] == [[1, 'Widget']]

    attack_response = client.get('/item', query_string={'name': "' OR 1=1 --"})
    assert attack_response.status_code == 200
    assert attack_response.get_json()['items'] == [], 'injected SQL returned unexpected rows'
