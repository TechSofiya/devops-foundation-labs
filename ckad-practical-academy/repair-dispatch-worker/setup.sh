#!/usr/bin/env bash
set -euo pipefail

# The intro hook and asset upload can overlap.
for ((attempt = 0; attempt < 30; attempt++)); do
  if [[ -s /root/dispatch-check.py && -s /root/dispatch-worker.py &&
        -s /root/dispatch-seed.yaml && -s /root/dispatch-deployment.yaml ]]; then
    exec python3 /root/dispatch-check.py setup
  fi
  sleep 1
done

echo "Dispatch Worker setup could not find its scenario assets in /root." >&2
exit 1
