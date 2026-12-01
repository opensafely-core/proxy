import pytest

from helpers import BASE_DOMAIN, Client, header_values


# # Only test with opensafely.org domains; others (e.g. ted.bennettoxford.org) don't
# # have /api/v2/ endpoints to proxy
# if [[ "$BASE_DOMAIN" == *opensafely.org ]]; then
pytestmark = pytest.mark.skipif(
    not BASE_DOMAIN.endswith("opensafely.org"),
    reason=f"no /api/v2/ endpoints to proxy for {BASE_DOMAIN}",
)


# RELEASE_PROXY_HOST=release.${BASE_DOMAIN}
client = Client(f"release.{BASE_DOMAIN}")


# # Confirm that the proxied URL resolves; we aren't providing a valid token or
# # user, so 403 is expected
# try "${RELEASE_PROXY_HOST}/api/v2/releases/workspace/test-age-distribution" 403
# assert-in-body 'Invalid user or token'
def test_releases_api():
    r = client.get("/api/v2/releases/workspace/test-age-distribution")
    assert r.status_code == 403
    assert "Invalid user or token" in r.text


# # test robots is disallowed
# try "${RELEASE_PROXY_HOST}/robots.txt" 200
# assert-in-body 'User-agent: *'
# assert-in-body 'Disallow: /'
# assert-header 'Content-Type: text/plain; charset=UTF-8'
def test_robots_txt_is_disallowed():
    r = client.get("/robots.txt")
    assert r.status_code == 200
    assert "User-agent: *" in r.text
    assert "Disallow: /" in r.text
    assert "text/plain; charset=UTF-8" in header_values(r, "Content-Type")
