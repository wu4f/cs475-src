#!/usr/bin/env bash
# First-boot and reboot setup for the DVWA VM (G09.2_Vulnerability Tools).
# Safe to run more than once: existing containers are started, and the
# database is initialized only when /var/lib/dvwa-initialized is absent.
set -euo pipefail

log() { echo "startup-dvwa: $*"; }

if ! command -v docker >/dev/null 2>&1 || ! command -v curl >/dev/null 2>&1; then
  export DEBIAN_FRONTEND=noninteractive
  apt-get update
  apt-get install -y docker.io curl
fi
systemctl enable --now docker

if ! docker network inspect dvwa-net >/dev/null 2>&1; then
  docker network create dvwa-net
fi

if ! docker inspect dvwa-db >/dev/null 2>&1; then
  docker run -d --name dvwa-db --restart unless-stopped --network dvwa-net \
    -e MARIADB_ROOT_PASSWORD=dvwa \
    -e MARIADB_DATABASE=dvwa \
    -e MARIADB_USER=dvwa \
    -e MARIADB_PASSWORD=p@ssw0rd \
    mariadb:10
else
  docker start dvwa-db || true
fi

if ! docker inspect dvwa >/dev/null 2>&1; then
  docker run -d --name dvwa --restart unless-stopped --network dvwa-net \
    -e DB_SERVER=dvwa-db \
    -e DEFAULT_SECURITY_LEVEL=low \
    -p 80:80 \
    ghcr.io/digininja/dvwa:latest
else
  docker start dvwa || true
fi

ready=0
for _ in $(seq 1 60); do
  if docker exec dvwa-db mariadb-admin ping -h localhost -udvwa -p'p@ssw0rd' --silent >/dev/null 2>&1 \
    && curl -fsS -o /dev/null http://localhost/setup.php; then
    ready=1
    break
  fi
  sleep 1
done
if [ "$ready" -ne 1 ]; then
  log "DVWA or MariaDB did not become ready within 60 seconds"
  exit 1
fi

if [ -f /var/lib/dvwa-initialized ]; then
  log "database already initialized"
  exit 0
fi

cookies=$(mktemp)
trap 'rm -f "$cookies"' EXIT

TOKEN=$(curl -s -c "$cookies" http://localhost/setup.php | grep -oP "user_token['\"]\s+value=['\"]\K[^'\"]+" || true)
if [ -z "$TOKEN" ]; then
  log "could not read the setup.php CSRF token"
  exit 1
fi
curl -s -b "$cookies" -c "$cookies" -X POST http://localhost/setup.php \
  -d "create_db=Create+%2F+Reset+Database&user_token=$TOKEN" >/dev/null

TOKEN=$(curl -s -b "$cookies" -c "$cookies" http://localhost/login.php | grep -oP "user_token['\"]\s+value=['\"]\K[^'\"]+" || true)
if [ -z "$TOKEN" ]; then
  log "could not read the login.php CSRF token"
  exit 1
fi
headers=$(curl -s -i -b "$cookies" -X POST http://localhost/login.php \
  --data-urlencode "username=admin" \
  --data-urlencode "password=password" \
  --data-urlencode "Login=Login" \
  --data-urlencode "user_token=$TOKEN")

if ! printf '%s\n' "$headers" | grep -qiE '^HTTP/[0-9.]+ 302'; then
  log "login as admin did not return 302"
  exit 1
fi
if ! printf '%s\n' "$headers" | grep -qiE '^Location: .*index\.php'; then
  log "login as admin did not redirect to index.php"
  exit 1
fi

touch /var/lib/dvwa-initialized
log "database initialized and admin login verified"
