#!/usr/bin/env bash
set -euo pipefail

exec timeout 15s bash /root/ckad-lab01-check.sh practice-pod
