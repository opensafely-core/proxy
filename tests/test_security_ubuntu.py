from helpers import BASE_DOMAIN, Client


# UBUNTU_SECURITY_PROXY_HOST=security-ubuntu.${BASE_DOMAIN}
client = Client(f"security-ubuntu.{BASE_DOMAIN}")


# try "${UBUNTU_SECURITY_PROXY_HOST}/ubuntu/" 200
# assert-in-body 'security.ubuntu.com'
# assert-in-body 'dists/'
def test_ubuntu_security():
    r = client.get("/ubuntu/", user_agent="curl/opensafely-proxy-tests")
    assert r.status_code == 200
    assert "security.ubuntu.com" in r.text
    assert "dists/" in r.text


# try "${UBUNTU_SECURITY_PROXY_HOST}/ubuntu/" 403 '' 'Googlebot'
def test_other_user_agents_are_forbidden():
    r = client.get("/ubuntu/", user_agent="Googlebot")
    assert r.status_code == 403
