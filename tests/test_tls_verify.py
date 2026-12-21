# Check that we verify upstream TLS certificates and that invalid certificates are
# handled correctly.

from helpers import Client


client = Client("tls-verify-test.invalid")


def test_good():
    r = client.get("/good")
    assert r.status_code == 200
    assert r.text == "TLS test upstream\n"


def test_self_signed():
    r = client.get("/self-signed")
    assert r.status_code == 502


def test_untrusted_root():
    r = client.get("/untrusted-root")
    assert r.status_code == 502


def test_expired():
    r = client.get("/expired")
    assert r.status_code == 502


def test_wrong_host():
    r = client.get("/wrong-host")
    assert r.status_code == 502
