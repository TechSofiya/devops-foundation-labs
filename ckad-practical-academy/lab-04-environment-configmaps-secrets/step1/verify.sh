#!/usr/bin/env bash
set -euo pipefail

exec timeout 27s python3 /root/lab04-check.py 1
