from urllib.parse import urljoin, urlsplit

from app import app


def test_go_keeps_redirects_on_application_origin():
    client = app.test_client()

    ordinary_response = client.get('/go')
    assert ordinary_response.status_code == 302
    assert ordinary_response.headers['Location'] == '/'

    attack_response = client.get(
        '/go',
        query_string={'next': 'https://attacker.example/marker'},
        base_url='http://localhost',
    )
    location = attack_response.headers.get('Location')
    if location is None:
        destination = urlsplit('http://localhost/')
    else:
        destination = urlsplit(urljoin('http://localhost/', location))

    assert (destination.scheme, destination.netloc) == ('http', 'localhost'), (
        f'external redirect escaped to {location}'
    )
