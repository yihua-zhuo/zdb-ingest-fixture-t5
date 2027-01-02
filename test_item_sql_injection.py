import sqlite3

from app import app


def test_item_name_does_not_return_rows_for_other_names(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)')
        conn.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('ordinary-item',), ('unrequested-marker',)],
        )

    with app.test_client() as client:
        ordinary = client.get('/item', query_string={'name': 'ordinary-item'})
        assert ordinary.get_json() == {'items': [[1, 'ordinary-item']]}

        attack = client.get(
            '/item', query_string={'name': "missing' OR 1=1 -- "}
        )
        attack_names = [row[1] for row in attack.get_json()['items']]
        assert attack_names == [], (
            'SQL injection returned rows outside the requested name match'
        )
