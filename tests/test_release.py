import pytest

from helpers import BASE_DOMAIN, Client, header_values


pytestmark = pytest.mark.skipif(
    not BASE_DOMAIN.endswith("opensafely.org"),
    reason=f"no /api/v2/ endpoints to proxy for {BASE_DOMAIN}",
)


client = Client(f"release.{BASE_DOMAIN}")


def test_releases_api():
    r = client.get("/api/v2/releases/workspace/test-age-distribution")
    assert r.status_code == 403
    assert "Invalid user or token" in r.text


def test_robots_txt_is_disallowed():
    r = client.get("/robots.txt")
    assert r.status_code == 200
    assert "User-agent: *" in r.text
    assert "Disallow: /" in r.text
    assert "text/plain; charset=UTF-8" in header_values(r, "Content-Type")
