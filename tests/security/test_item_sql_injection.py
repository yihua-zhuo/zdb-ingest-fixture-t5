import sqlite3

from app import app


def test_item_name_does_not_broaden_sqlite_lookup(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as conn:
        conn.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)')
        conn.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('catalog-visible',), ('unrelated-record',)],
        )

    client = app.test_client()

    ordinary_response = client.get('/item', query_string={'name': 'catalog-visible'})
    assert ordinary_response.status_code == 200
    assert ordinary_response.json['items'] == [[1, 'catalog-visible']]

    attack = "unmatched' OR '1'='1' -- "
    attack_response = client.get('/item', query_string={'name': attack})
    assert attack_response.status_code == 200
    assert attack_response.json['items'] == [], (
        'SQL injection returned rows outside the requested name'
    )
