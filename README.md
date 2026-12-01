# Proxy servers for OpenSAFELY

To secure and limit access to external services, the OpenSAFELY platform
maintains a proxy service. OpenSAFELY backends explicitly use these proxies
when they need to access external data.

This repository produces a Docker image that uses nginx to host five proxy
domains, configured across four nginx config files:

 * github-proxy.opensafely.org: this provides access to *only* opensafely
   repositories hosted on https://github.com, and not other repositories. It
   also restricts access to certain paths within those organisations.

 * docker-proxy.opensafely.org: this provides read only access to docker images
   published by specific Github organistions on https://ghcr.io, the Github
   Container Registry, where the docker images for running the study code are
   stored.

 * archive-ubuntu.opensafely.org and security-ubuntu.opensafely.org: this provides
   proxy access to the Ubuntu APT repositories at http://archive.ubuntu.com and
   http://security.ubuntu.com so that machines running within the secure environments
   can be kept up-to-date.

 * release.opensafely.org: this provides proxy access to the /api/v2/releases/* and
   /api/v2/airlock/events job-server API endpoints on https://jobs.opensafely.org.

Whilst the last two are very simple, the first two require some shenanigans in
order to proxy git http protocol and docker registry API v2.0 protocol.

Of particular note is that ghcr.io issues 307 redirects for blob urls to
a Fastly CDN url. Normally, this is pass back to the client, which fetchs the
CDN url. However, that won't work in our backends, as we do not have access to
Fastly. So, we use an `internal` nginx handler to resolve and fetch the Fastly
url, and return the response to the original client.  Basically, we follow the
redirect in nginx.

## Disabled changelogs.ubuntu.com proxy.

We also have a disabled config to allow proxying to changelogs.ubuntu.org. This
may need to be temporarily re-enabled if we need to use do-release-upgrade tool
in backends to enable major OS upgrades. 

To re-enable:

1. Rename `nginx/templates/changelogs.opensafely.org.conf.template.disabled` to `nginx/templates/changelogs.opensafely.org.conf.template`
2. Remove the skip marker in `tests/test_changelogs.py` to reenable tests


## Building docker image

To build

    just build

## Running

This will run the container in docker on port 8080. It uses `network_mode:
host` in order to have access to the hosts resolver at 127.0.0.53. It defaults to using `BASE_DOMAIN=opensafely.org`

    just run

Because we use handle redirects dynamically, we need to configure a DNS
resolver at run time.  We use 127.0.0.53 by default, assuming you are running
modern Ubuntu, you may need to use something different by editing .env

The public proxy hostnames are also configured at run time via
`BASE_DOMAIN`. With the default `BASE_DOMAIN=opensafely.org`, the image serves
`github-proxy.opensafely.org` and `docker-proxy.opensafely.org`. Setting
`BASE_DOMAIN` to a different suffix lets you deploy the same image for another
domain while keeping the same subdomains.

## Testing

To run basic tests, defaulting to using `BASE_DOMAIN=opensafely.org`

    just test

This will build and run the image and run the pytest tests in `tests/`, which are basic
http tests.  The tests send requests straight to the proxy on 127.0.0.1:8080, setting
the `Host` header to select the virtual host, so they don't need DNS or TLS.

To run them against an already running proxy:

    uv run pytest tests

You can inspect the nginx logs with:

    docker compose logs proxy


## Integration tests

Full integraton tests can only be run against the current production
deployment, as it requires TLS and DNS:

    ./tests/full-tests.sh


## Debug build

If you change SERVICE=debug in .env, `just run` will use the debug docker
compose service, which runs with nginx debug logs. This is very verbose, but
logs all request and response headers, so can be useful.

To look at the debug logs, you can do:

    docker compose logs debug


## Deployment notes

The proxy is deployed like any other dokku app, as a docker image.  This means
the proxy is behind dokku's nginx, so doesn't handle TLS. The flow is:

    HTTPS/433 --> dokku nginx --> HTTP/8080 --> proxy nginx --> HTTPS/443 --> Proxied domain

This means we need to pay attention to some nginx settings on the dokku nginx
too.  Specifically, in order to successfully get user keys from Github, some
buffer settings need to be tweaked - in both the conf file in this repo as well
as the dokku config. You can do this thusly:

```
dokku:~$ dokku nginx:set proxy proxy-busy-buffers-size 16k
=====> Setting proxy-busy-buffers-size to 16k
dokku:~$ dokku nginx:set proxy proxy-buffer-size 16k
=====> Setting proxy-buffer-size to 16k
dokku:~$ dokku ps:restart proxy
```

### Adding a new proxied domain

Adding a `nginx/templates/<new-proxy>.conf.template` file to this repo and merging will build and deploy the
dokku app automatically. To get the new domain working, you also need to:

1) Add a DNS record for the proxied domain in cloudflare, pointing at dokku4's IP.
2) Add a domain to the dokku app. On dokku4:
    ```
    dokku domains:add proxy <new-proxy>.opensafely.org
    ```
3) Generate certs for the new domain (existing valid certs will be skipped)
    ```
    dokku letsencrypt:enable proxy
    ```
