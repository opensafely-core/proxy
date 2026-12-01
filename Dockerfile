FROM nginx:1.31.10 AS opensafely-proxy
# Default orgs, must be pipe separated as are fed into a regex match
# Can be overridden via run time env var
ENV ORGS=opensafely|opensafely-core|opensafely-actions
ENV BASE_DOMAIN=opensafely.org
ENV PORT=8080
COPY nginx/nginx.conf /etc/nginx/nginx.conf
COPY nginx/templates/*.conf.template /etc/nginx/templates/
