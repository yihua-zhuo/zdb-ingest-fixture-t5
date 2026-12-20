from urllib.parse import urlsplit

from app import app


def test_go_does_not_redirect_to_an_external_origin():
    client = app.test_client()
    response = client.get(
        '/go', query_string={'next': 'https://outside.invalid/marker'}
    )

    location = urlsplit(response.headers.get('Location', ''))
    assert location.netloc in ('', 'localhost'), (
        'redirect must not target an external origin'
    )
