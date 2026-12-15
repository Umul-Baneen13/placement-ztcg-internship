# Build the frontend with fixed Node and Alpine releases.
FROM node:22.24.0-alpine3.24 AS builder
WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .
RUN npm run build

# Runtime contains Nginx and static files only; Node/npm stay in builder.
FROM nginx:1.31.11-alpine3.24 AS runtime
RUN addgroup -S -g 10001 appuser \
    && adduser -S -D -H -u 10001 -G appuser appuser \
    && rm -f /etc/nginx/conf.d/default.conf \
    && mkdir -p /var/cache/nginx /tmp/client_temp /tmp/proxy_temp \
       /tmp/fastcgi_temp /tmp/uwsgi_temp /tmp/scgi_temp \
    && chown -R appuser:appuser /var/cache/nginx /tmp/client_temp \
       /tmp/proxy_temp /tmp/fastcgi_temp /tmp/uwsgi_temp /tmp/scgi_temp

COPY --from=builder --chown=0:0 /app/dist/ /usr/share/nginx/html/
COPY --chown=0:0 nginx.conf /etc/nginx/nginx.conf

USER 10001:10001
EXPOSE 8080 8443

HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD wget -q -O /dev/null http://127.0.0.1:8080/healthz || exit 1

CMD ["nginx", "-g", "daemon off;"]
