from helpers import BASE_DOMAIN, Client, header_values


# GITHUB_PROXY_HOST=github-proxy.${BASE_DOMAIN}
client = Client(f"github-proxy.{BASE_DOMAIN}")


def git_post(client, path, type_):
    return client.post(
        path,
        headers={
            "accept-encoding": "deflate, gzip, br, zstd",
            "content-type": f"application/x-{type_}-request",
            "accept": f"application/x-{type_}-result",
            "git-protocol": "version=2",
        },
    )


# # test robots is disallowed
# try "${GITHUB_PROXY_HOST}/robots.txt" 200
# assert-in-body 'User-agent: *'
# assert-in-body 'Disallow: /'
# assert-header 'Content-Type: text/plain; charset=UTF-8'
def test_robots_txt_is_disallowed():
    r = client.get("/robots.txt")
    assert r.status_code == 200
    assert "User-agent: *" in r.text
    assert "Disallow: /" in r.text
    assert "text/plain; charset=UTF-8" in header_values(r, "Content-Type")


# # test we can query the clone metadata endpoint
# try "${GITHUB_PROXY_HOST}/opensafely/documentation/info/refs?service=git-upload-pack" 200
# assert-header 'X-GitHub-Request-Id:'
def test_clone_metadata_endpoint():
    r = client.get("/opensafely/documentation/info/refs?service=git-upload-pack")
    assert r.status_code == 200
    assert "X-GitHub-Request-Id" in r.headers


# # test we can query the actul clone endpoint on public repo
# git-post git-upload-pack "${GITHUB_PROXY_HOST}/opensafely/documentation/git-upload-pack" 200
# assert-header 'X-GitHub-Request-Id:'
def test_clone_endpoint_public_repo():
    r = git_post(client, "/opensafely/documentation/git-upload-pack", "git-upload-pack")
    assert r.status_code == 200
    assert "X-GitHub-Request-Id" in r.headers


# # test we can query the actul clone endpoint on private repo
# git-post git-upload-pack "${GITHUB_PROXY_HOST}/opensafely/server-instructions/git-upload-pack" 401
# assert-header 'X-GitHub-Request-Id:'
def test_clone_endpoint_private_repo():
    r = git_post(
        client, "/opensafely/server-instructions/git-upload-pack", "git-upload-pack"
    )
    assert r.status_code == 401
    assert "X-GitHub-Request-Id" in r.headers


# # test we cannot query the push metadata endpoint
# try "${GITHUB_PROXY_HOST}/opensafely/documentation/info/refs?service=git-receive-pack" 403
def test_push_metadata_endpoint_is_forbidden():
    r = client.get("/opensafely/documentation/info/refs?service=git-receive-pack")
    assert r.status_code == 403


# # test we cannot query the actual push endpoint
# git-post git-recieve-pack "${GITHUB_PROXY_HOST}/opensafely/documentation/git-receive-pack" 403
def test_push_endpoint_is_forbidden():
    r = git_post(
        client, "/opensafely/documentation/git-receive-pack", "git-recieve-pack"
    )
    assert r.status_code == 403


# # test we cannot access other parts of the repo
# try "${GITHUB_PROXY_HOST}/opensafely/documentation" 403
def test_other_parts_of_repo_are_forbidden():
    r = client.get("/opensafely/documentation")
    assert r.status_code == 403


# # test we cannot access other /info/refs queries
# try "${GITHUB_PROXY_HOST}/opensafely/documentation/info/refs?foo=bar" 403
def test_other_info_refs_queries_are_forbidden():
    r = client.get("/opensafely/documentation/info/refs?foo=bar")
    assert r.status_code == 403


# # test we cannot access other parts of the repo
# try "${GITHUB_PROXY_HOST}/opensafely-core/job-runner" 403
def test_other_parts_of_other_repo_are_forbidden():
    r = client.get("/opensafely-core/job-runner")
    assert r.status_code == 403


# # test for opensafely-actions org
# try "${GITHUB_PROXY_HOST}/opensafely-actions/safetab/info/refs?service=git-upload-pack" 200
# assert-header 'X-GitHub-Request-Id:'
def test_opensafely_actions_org():
    r = client.get("/opensafely-actions/safetab/info/refs?service=git-upload-pack")
    assert r.status_code == 200
    assert "X-GitHub-Request-Id" in r.headers


# # test other orgs are 403'd, even when they exist
# try "${GITHUB_PROXY_HOST}/torvalds/linux/info/refs?service=git-upload-pack" 403
# assert-in-body 'This proxy only supports fetching commits from specific github organisations.'
# assert-header 'Content-Type: text/plain; charset=UTF-8'
def test_other_orgs_are_forbidden():
    r = client.get("/torvalds/linux/info/refs?service=git-upload-pack")
    assert r.status_code == 403
    assert (
        "This proxy only supports fetching commits from specific github organisations."
        in r.text
    )
    assert "text/plain; charset=UTF-8" in header_values(r, "Content-Type")


# # test keys
# try "${GITHUB_PROXY_HOST}/bloodearnest.keys" 200
# assert-in-body ed25519
def test_keys():
    r = client.get("/bloodearnest.keys")
    assert r.status_code == 200
    assert "ed25519" in r.text
