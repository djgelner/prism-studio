#!/bin/sh
set -eu
unset DOCKER_HOST DOCKER_CONTEXT DOCKER_TLS DOCKER_TLS_VERIFY DOCKER_CERT_PATH
exec docker --host=unix:///var/run/docker.sock run --rm --pull=never -i \
  --network=none --read-only --tmpfs /tmp:rw,noexec,nosuid,nodev,size=8m,mode=1777 \
  --cap-drop=ALL --security-opt=no-new-privileges --user=1000:1000 \
  --memory=256m --memory-swap=256m --pids-limit=32 --cpus=1 \
  -e HTTP_PROXY= -e HTTPS_PROXY= -e ALL_PROXY= -e NO_PROXY= -e FTP_PROXY= \
  -e http_proxy= -e https_proxy= -e all_proxy= -e no_proxy= -e ftp_proxy= \
  prism-remotion:1
