import subprocess

from app import app


def test_ping_does_not_probe_a_caller_selected_host(monkeypatch):
    requested_hosts = []

    def fake_run(args, **kwargs):
        requested_hosts.append(args[-1])
        return subprocess.CompletedProcess(args, 0, stdout='stubbed ping output', stderr='')

    monkeypatch.setattr(subprocess, 'run', fake_run)
    selected_host = 'probe-target.invalid'

    response = app.test_client().get('/ping', query_string={'host': selected_host})

    assert response.status_code == 200
    assert selected_host not in requested_hosts, 'caller-selected host reached ping boundary'
