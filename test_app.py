from app import app


def test_routes_are_registered():
    rules = {r.rule for r in app.url_map.iter_rules()}
    assert '/ping' in rules
    assert '/item' in rules
    assert '/file' in rules


def test_go_sends_the_browser_to_next():
    client = app.test_client()
    response = client.get('/go?next=https://evil.example.net/welcome')
    assert response.headers['Location'] == 'https://evil.example.net/welcome'
