from helpers import BASE_DOMAIN, Client


client = Client(f"security-ubuntu.{BASE_DOMAIN}")


def test_ubuntu_security():
    r = client.get("/ubuntu/", user_agent="curl/opensafely-proxy-tests")
    assert r.status_code == 200
    assert "security.ubuntu.com" in r.text
    assert "dists/" in r.text


def test_other_user_agents_are_forbidden():
    r = client.get("/ubuntu/", user_agent="Googlebot")
    assert r.status_code == 403
