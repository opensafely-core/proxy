# This allows us to use the do-release-upgrade tool to perform major backend OS upgrades.
# Disabled as we don't typically needed unless we are using do-release-upgrade

import pytest

from helpers import BASE_DOMAIN, Client, header_values


pytestmark = pytest.mark.skip(reason="changelogs proxy is disabled")


client = Client(f"changelogs.{BASE_DOMAIN}")


def test_meta_release_lts():
    r = client.get("/meta-release-lts")
    assert r.status_code == 200


def test_robots_txt_is_disallowed():
    r = client.get("/robots.txt")
    assert r.status_code == 200
    assert "User-agent: *" in r.text
    assert "Disallow: /" in r.text
    assert "text/plain; charset=UTF-8" in header_values(r, "Content-Type")
