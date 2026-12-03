# Compose rolling replacement

## Start v1

Start with `image: resilient-service:v1` in [compose.yaml](compose.yaml).

```sh
sh ./start.sh
docker compose ps
```

Record the `v1` container name from the output.

## Add v2

```sh
docker build --build-arg APP_VERSION=v2 -t resilient-service:v2 .
```

Change `image:` in `compose.yaml` to `resilient-service:v2`. `--no-recreate` keeps the existing `v1` container running while Compose starts the second replica from `v2`.

```sh
docker compose up -d --scale app=2 --no-recreate --wait --wait-timeout 60
docker compose ps
```

## Retire v1

The replicas have different localhost ports. Check `/version` on the new port once both containers are healthy. When it returns `v2`, use the recorded name in place of `OLD_CONTAINER`.

```sh
docker stop OLD_CONTAINER
docker rm OLD_CONTAINER
```

Check `/version` on the remaining replica. Run `docker compose down` to clean up and set the image tag back to `v1` to repeat the demo.

## For a rollout under continuous traffic

A Kubernetes Service gives callers a stable URL during the rollout. Use a Deployment with two replicas, readiness checks, `maxUnavailable: 0`, and `maxSurge: 1`. Allow old pods to drain before shutdown. Send traffic to `/version` during the upgrade and record the request count, errors, and timeouts.
