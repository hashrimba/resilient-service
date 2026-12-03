# resilient-service

A small Flask API served by Gunicorn and run locally with Docker Compose.

## Start

Run [start.sh](start.sh) from the project directory.

```sh
sh ./start.sh
```

The script builds `resilient-service:v1`, starts it with Compose, and prints its localhost address once healthy. If the image is already built, run `docker compose up --wait` and use `docker compose port app 8080` to get the address.

## Check

Use the printed address. For example, if it shows `127.0.0.1:32768`, run these checks.

```sh
curl -fsS http://127.0.0.1:32768/healthz
curl -fsS http://127.0.0.1:32768/version
```

Both routes should return HTTP 200. `/healthz` returns `{"status":"ok"}` and `/version` returns `{"version":"v1"}` for the default build.

## Message API

`GET /` returns `{"message":"Hello, world!"}`.

| Request | Action |
| --- | --- |
| `POST /messages` | Create a message and return its ID |
| `GET /messages` | List messages |
| `GET /messages/{id}` | Read a message |
| `PUT /messages/{id}` | Update a message |
| `DELETE /messages/{id}` | Delete a message |

For `POST` and `PUT`, send `{"text":"Hello, world!"}` with `Content-Type: application/json`. Each worker keeps its own messages in memory. When a worker restarts, its list starts empty.

## Stop

```sh
docker compose down
```

The [SRE runbook](RUNBOOK.md) covers what to alert on, how to investigate failed requests, and how to verify recovery.

## Tests

With the Python dependencies in [requirements.txt](requirements.txt) installed, run the [route tests](test_app.py) from the project directory.

```sh
python -m unittest -v
```

## Rollout demo

The [rollout guide](ROLLING-UPDATE.md) shows how to keep the old version running until the new version is healthy.
