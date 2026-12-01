# This allows us to use the do-release-upgrade tool to perform major backend OS upgrades.
# Disabled as we don't typically needed unless we are using do-release-upgrade

import pytest

from helpers import BASE_DOMAIN, Client, header_values


pytestmark = pytest.mark.skip(reason="changelogs proxy is disabled")


# CHANGELOGS_PROXY_HOST=changelogs.${BASE_DOMAIN}
client = Client(f"changelogs.{BASE_DOMAIN}")


# try "${CHANGELOGS_PROXY_HOST}/meta-release-lts" 200
def test_meta_release_lts():
    r = client.get("/meta-release-lts")
    assert r.status_code == 200


# # test robots is disallowed
# try "${CHANGELOGS_PROXY_HOST}/robots.txt" 200
# assert-in-body 'User-agent: *'
# assert-in-body 'Disallow: /'
# assert-header 'Content-Type: text/plain; charset=UTF-8'
def test_robots_txt_is_disallowed():
    r = client.get("/robots.txt")
    assert r.status_code == 200
    assert "User-agent: *" in r.text
    assert "Disallow: /" in r.text
    assert "text/plain; charset=UTF-8" in header_values(r, "Content-Type")
