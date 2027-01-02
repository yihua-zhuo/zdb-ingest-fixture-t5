from urllib.parse import urlsplit

from app import app


def test_go_allows_local_redirect_but_rejects_external_destination():
    client = app.test_client()

    ordinary = client.get('/go', query_string={'next': '/'})
    assert ordinary.status_code == 302
    assert urlsplit(ordinary.headers['Location']).path == '/'

    attack = client.get('/go', query_string={'next': 'https://attacker.invalid/marker'})
    location = attack.headers.get('Location', '')
    assert attack.status_code != 302 or urlsplit(location).hostname != 'attacker.invalid', (
        'the /go route redirected to the attacker-selected destination'
    )
