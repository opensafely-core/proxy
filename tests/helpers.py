"""Helpers for testing the proxy.

The tests send plain HTTP requests directly to a locally running proxy at 127.0.0.1:8080
(started automatically via `just test`) and set the Host header to choose which virtual
host handles each request.  This means they need no DNS or TLS, so they can run locally
and in CI.
"""

import os

import requests


BASE_DOMAIN = os.environ.get("BASE_DOMAIN", "opensafely.org")
PROXY_URL = "http://127.0.0.1:8080"


class Client:
    """Client for one of the proxy's virtual hosts."""

    def __init__(self, host):
        self.host = host

    def get(self, path, token=None, user_agent=None):
        headers = {"Host": self.host}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        if user_agent:
            headers["User-Agent"] = user_agent
        return requests.get(PROXY_URL + path, headers=headers, allow_redirects=False)

    def post(self, path, headers=None):
        headers = {"Host": self.host, **(headers or {})}
        return requests.post(PROXY_URL + path, headers=headers, allow_redirects=False)


def header_values(response, name):
    """Return every value of a response header.

    This is needed because our nginx config can send multiple Content-Type headers.
    """
    return response.raw.headers.getlist(name)
