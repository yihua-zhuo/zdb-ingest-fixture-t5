from urllib.parse import urljoin, urlparse

from app import app


def test_go_keeps_redirects_on_the_application_origin():
    client = app.test_client()

    ordinary = client.get("/go", query_string={"next": "/"})
    assert ordinary.status_code == 302
    assert ordinary.headers["Location"] == "/"

    attack = client.get(
        "/go",
        query_string={"next": "https://evil.example.net/welcome"},
    )
    if attack.status_code < 400:
        destination = urlparse(urljoin("http://localhost/", attack.headers["Location"]))
        assert destination.netloc == "localhost", "redirect target points outside the application origin"
    else:
        assert attack.status_code >= 400
