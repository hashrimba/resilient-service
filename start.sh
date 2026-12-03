#!/bin/sh
set -eu

docker build --build-arg APP_VERSION=v1 -t resilient-service:v1 .
docker compose up --wait
docker compose port app 8080
