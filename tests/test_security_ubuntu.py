from helpers import BASE_DOMAIN, Client


client = Client(f"security-ubuntu.{BASE_DOMAIN}")
INRELEASE_PATH = "/ubuntu/dists/noble-security/InRelease"


def test_ubuntu_security():
    r = client.get(INRELEASE_PATH, user_agent="curl/opensafely-proxy-tests")
    assert r.status_code == 200
    assert r.text.startswith("-----BEGIN PGP SIGNED MESSAGE-----")
    assert "Suite: noble-security" in r.text.splitlines()


def test_other_user_agents_are_forbidden():
    r = client.get(INRELEASE_PATH, user_agent="Googlebot")
    assert r.status_code == 403
