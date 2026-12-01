from helpers import BASE_DOMAIN, Client, header_values


# DOCKER_PROXY_HOST=docker-proxy.${BASE_DOMAIN}
client = Client(f"docker-proxy.{BASE_DOMAIN}")


# # test robots is disallowed
# try "${DOCKER_PROXY_HOST}/robots.txt" 200
# assert-in-body 'User-agent: *'
# assert-in-body 'Disallow: /'
# assert-header 'Content-Type: text/plain; charset=UTF-8'
def test_robots_txt_is_disallowed():
    r = client.get("/robots.txt")
    assert r.status_code == 200
    assert "User-agent: *" in r.text
    assert "Disallow: /" in r.text
    assert "text/plain; charset=UTF-8" in header_values(r, "Content-Type")


# # test the initial docker request is rewritten correctly
# try "${DOCKER_PROXY_HOST}/v2/" 401
# assert-in-body '{"errors":[{"code":"UNAUTHORIZED","message":"authentication required"}]}'
# assert-header 'X-GitHub-Request-Id:'
# assert-header "Www-Authenticate: Bearer realm=\"https://${DOCKER_PROXY_HOST}/token\",service=\"${DOCKER_PROXY_HOST}\",scope=\"repository:user/image:pull\""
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


# # test other projects are 404'd
# try "${DOCKER_PROXY_HOST}/v2/other/project" 404
# assert-in-body '{ "errors": [{"code": "NAME_UNKNOWN", "message": "only opensafely repositories allowed" }] }';
# assert-header 'Content-Type: application/json; charset=UTF-8'
def test_other_projects_are_not_found():
    r = client.get("/v2/other/project")
    assert r.status_code == 404
    assert (
        '{ "errors": [{"code": "NAME_UNKNOWN", "message": "only opensafely repositories allowed" }] }'
        in r.text
    )
    assert "application/json; charset=UTF-8" in header_values(r, "Content-Type")


# # test the anonlymous login dance. ffs.
# # get a token
# try "${DOCKER_PROXY_HOST}/token?scope=repository%3Aopensafely-core%2Fairlock%3Apull&service=ghcr.io" 200
# token=$(jq -r .token < "$body")
#
# # use the token to get the manifest
# try "${DOCKER_PROXY_HOST}/v2/opensafely-core/busybox/manifests/latest" 200 "$token"
# digest=$(jq -r .config.digest < "$body")
#
# # try download a content blob, which will test our internal redirect handling,
# # including the strict ssl/host config
# try "${DOCKER_PROXY_HOST}/v2/opensafely-core/busybox/blobs/$digest?" 200 "$token"
def test_anonymous_login_and_pull():
    r = client.get(
        "/token?scope=repository%3Aopensafely-core%2Fairlock%3Apull&service=ghcr.io"
    )
    assert r.status_code == 200
    token = r.json()["token"]

    r = client.get("/v2/opensafely-core/busybox/manifests/latest", token=token)
    assert r.status_code == 200
    digest = r.json()["config"]["digest"]

    r = client.get(f"/v2/opensafely-core/busybox/blobs/{digest}?", token=token)
    assert r.status_code == 200
