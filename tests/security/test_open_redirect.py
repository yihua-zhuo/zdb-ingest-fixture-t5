from urllib.parse import urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_destination():
    client = app.test_client()

    benign_response = client.get('/go', query_string={'next': '/catalog'})
    assert benign_response.status_code == 302
    assert urlsplit(benign_response.headers['Location']).path == '/catalog'

    attack_response = client.get('/go', query_string={'next': 'https://attacker.invalid/marker'})
    location = attack_response.headers.get('Location', '')
    assert not urlsplit(location).netloc, f'external redirect destination was accepted: {location}'
