from helpers import BASE_DOMAIN, Client, header_values


client = Client(f"docker-proxy.{BASE_DOMAIN}")


def test_robots_txt_is_disallowed():
    r = client.get("/robots.txt")
    assert r.status_code == 200
    assert "User-agent: *" in r.text
    assert "Disallow: /" in r.text
    assert "text/plain; charset=UTF-8" in header_values(r, "Content-Type")


def test_initial_request_is_rewritten():
    r = client.get("/v2/")
    assert r.status_code == 401
    assert (
        '{"errors":[{"code":"UNAUTHORIZED","message":"authentication required"}]}'
        in r.text
    )
    assert "X-GitHub-Request-Id" in r.headers
    assert r.headers["Www-Authenticate"] == (
        f'Bearer realm="https://{client.host}/token",'
        f'service="{client.host}",'
        'scope="repository:user/image:pull"'
    )


def test_other_projects_are_not_found():
    r = client.get("/v2/other/project")
    assert r.status_code == 404
    assert (
        '{ "errors": [{"code": "NAME_UNKNOWN", "message": "only opensafely repositories allowed" }] }'
        in r.text
    )
    assert "application/json; charset=UTF-8" in header_values(r, "Content-Type")


def test_anonymous_login_and_pull():
    r = client.get(
        "/token?scope=repository%3Aopensafely-core%2Fairlock%3Apull&service=ghcr.io"
    )
    assert r.status_code == 200
    token = r.json()["token"]

    r = client.get("/v2/opensafely-core/busybox/manifests/latest", token=token)
    assert r.status_code == 200
    digest = r.json()["config"]["digest"]

    # Downloading a blob tests our internal redirect handling, including the
    # strict ssl/host config
    r = client.get(f"/v2/opensafely-core/busybox/blobs/{digest}?", token=token)
    assert r.status_code == 200
