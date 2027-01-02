from urllib.parse import urlsplit

from app import app


def test_go_allows_local_redirects_but_not_external_destinations():
    client = app.test_client()

    ordinary_response = client.get('/go', query_string={'next': '/catalog'})
    assert ordinary_response.status_code == 302
    assert ordinary_response.headers['Location'] == '/catalog'

    attack_response = client.get(
        '/go', query_string={'next': 'https://attacker.invalid/marker'}
    )
    assert attack_response.status_code == 302
    assert urlsplit(attack_response.headers['Location']).hostname in (None, 'localhost')
