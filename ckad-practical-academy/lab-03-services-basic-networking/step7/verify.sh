#!/usr/bin/env bash
set -euo pipefail

exec timeout 25s python3 /root/lab03-check.py 7
