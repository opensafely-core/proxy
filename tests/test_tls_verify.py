# Check that we verify upstream TLS certificates and that invalid certificates are
# handled correctly.

from helpers import Client


# TLS_VERIFY_TEST_HOST=tls-verify-test.invalid
client = Client("tls-verify-test.invalid")


# try "${TLS_VERIFY_TEST_HOST}/good" 200
def test_good():
    r = client.get("/good")
    assert r.status_code == 200


# try "${TLS_VERIFY_TEST_HOST}/self-signed" 502
def test_self_signed():
    r = client.get("/self-signed")
    assert r.status_code == 502


# try "${TLS_VERIFY_TEST_HOST}/untrusted-root" 502
def test_untrusted_root():
    r = client.get("/untrusted-root")
    assert r.status_code == 502


# try "${TLS_VERIFY_TEST_HOST}/expired" 502
def test_expired():
    r = client.get("/expired")
    assert r.status_code == 502


# try "${TLS_VERIFY_TEST_HOST}/wrong-host" 502
def test_wrong_host():
    r = client.get("/wrong-host")
    assert r.status_code == 502
