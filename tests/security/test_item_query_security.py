import sqlite3

from app import app


def test_item_name_cannot_select_another_row(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as connection:
        connection.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)')
        connection.executemany(
            'INSERT INTO items (name) VALUES (?)',
            [('ordinary-item',), ('marker-row',)],
        )

    client = app.test_client()
    benign_response = client.get('/item', query_string={'name': 'ordinary-item'})
    attack_response = client.get(
        '/item',
        query_string={'name': "missing' OR name='marker-row"},
    )

    assert benign_response.get_json()['items'] == [[1, 'ordinary-item']]
    assert attack_response.get_json()['items'] == [], 'injected name selected another item'
