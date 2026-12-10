#!/usr/bin/env bash
set -euo pipefail

exec timeout 20s python3 /root/lab02-check.py 6
