#!/bin/sh

set -e
mkdir -p /var/run/sshd /root/.ssh
[ ! -f /root/.ssh/authorized_keys ] && touch /root/.ssh/authorized_keys
echo "[entrypoint] Starting SSHD..."
/usr/sbin/sshd -D -e
