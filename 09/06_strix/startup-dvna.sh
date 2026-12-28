#!/usr/bin/env bash
# First-boot and reboot setup for the DVNA VM (G09.2_Vulnerability Tools).
# Safe to run more than once: an existing container is started, and the
# student account is registered only when /var/lib/dvna-initialized is absent.
set -euo pipefail

log() { echo "startup-dvna: $*"; }

if ! command -v docker >/dev/null 2>&1 || ! command -v curl >/dev/null 2>&1; then
  export DEBIAN_FRONTEND=noninteractive
  apt-get update
  apt-get install -y docker.io curl
fi
systemctl enable --now docker

if ! docker inspect dvna >/dev/null 2>&1; then
  docker run -d --name dvna --restart unless-stopped -p 9090:9090 appsecco/dvna:sqlite
else
  docker start dvna || true
fi

ready=0
for _ in $(seq 1 60); do
  if curl -fsS -o /dev/null http://localhost:9090/login; then
    ready=1
    break
  fi
  sleep 1
done
if [ "$ready" -ne 1 ]; then
  log "DVNA did not become ready within 60 seconds"
  exit 1
fi

if [ -f /var/lib/dvna-initialized ]; then
  log "student account already registered"
  exit 0
fi

redirect_to_learn() {
  printf '%s\n' "$1" | grep -qiE '^HTTP/[0-9.]+ 302' \
    && printf '%s\n' "$1" | grep -qiE '^Location: .*/learn'
}

headers=$(curl -s -i -X POST http://localhost:9090/register \
  -d "name=Student&username=student&email=student@example.com&password=password&cpassword=password")

if ! redirect_to_learn "$headers"; then
  # A previous run may have created the account before writing the marker.
  headers=$(curl -s -i -X POST http://localhost:9090/login \
    -d "username=student&password=password")
  if ! redirect_to_learn "$headers"; then
    log "could not register or log in as student"
    exit 1
  fi
fi

touch /var/lib/dvna-initialized
log "student account ready"
