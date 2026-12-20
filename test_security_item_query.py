import sqlite3

import pytest

from app import app


@pytest.mark.parametrize('route', ['/item', '/item2'])
def test_item_routes_do_not_return_rows_for_an_injected_name(
    route, tmp_path, monkeypatch
):
    monkeypatch.chdir(tmp_path)
    with sqlite3.connect('shop.db') as connection:
        connection.execute('CREATE TABLE items (id INTEGER, name TEXT)')
        connection.executemany(
            'INSERT INTO items (id, name) VALUES (?, ?)',
            [(1, 'requested'), (2, 'unrelated-marker')],
        )

    response = app.test_client().get(
        route, query_string={'name': "' OR 1=1 --"}
    )

    assert response.status_code != 200 or response.get_json()['items'] == [], (
        'query must not return rows outside the requested name'
    )
