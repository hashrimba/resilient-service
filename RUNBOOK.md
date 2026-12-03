# resilient-service SRE runbook

## Availability alert

Alert if `GET /version` through the published URL times out or fails to return HTTP 200 for two minutes. This checks the same path a caller uses.

```sh
docker compose ps app
docker compose logs --tail 30 app
```

If the app stays unhealthy, capture the logs, run `docker compose restart app`, and confirm `/version` returns HTTP 200. Restarting the app clears its in-memory messages.

## Verify automatic restart

Once the app is healthy and has been up for at least 10 seconds, replace `CONTAINER_NAME` with its name from `docker compose ps app`. Record the restart count, then send `SIGTERM` to Gunicorn.

```sh
docker inspect --format '{{.RestartCount}}' CONTAINER_NAME
docker compose exec -T app sh -c 'kill -TERM 1'
```

When the app is healthy again, repeat `docker inspect` on the same container. The restart count should be higher and `/version` should return HTTP 200.

## Build and start a tagged image

```sh
docker build --build-arg APP_VERSION=v1 -t resilient-service:v1 .
docker compose up --wait
docker compose port app 8080
```

`APP_VERSION` sets what `/version` reports. Compose reads the local tag from `image:` in [compose.yaml](compose.yaml).

## Future scope

- Customize Compose log rotation with `max-size` and `max-file` for the selected log driver.
- Run the service on kind with Helm. Upgrade from `v1` to `v2` under traffic and record the request and failure counts.
- Implement the availability alert with Prometheus, Blackbox Exporter, and Alertmanager.
- Ship node container logs to Elasticsearch with Filebeat. Use a PVC for Elasticsearch storage if self-hosted.
