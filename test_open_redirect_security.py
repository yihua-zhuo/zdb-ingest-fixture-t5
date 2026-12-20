from urllib.parse import urlsplit

from app import app


def test_go_keeps_external_next_urls_on_the_application_origin():
    response = app.test_client().get(
        "/go", query_string={"next": "https://evil.example.net/welcome"}
    )
    destination = urlsplit(response.headers["Location"])

    assert destination.hostname in (None, "localhost"), (
        "redirect host must remain on the application origin"
    )
    assert destination.scheme in ("", "http"), (
        "redirect scheme must remain on the application origin"
    )
