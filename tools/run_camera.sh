#!/usr/bin/env bash
set -eu
base=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
if [ "$(getconf LONG_BIT)" = 32 ]; then
  exec bash "$base/tools/run_camera_32bit.sh" "$@"
fi
if [ ! -x "$base/.venv-camera/bin/python" ]; then
  printf '%s\n' 'Install first: python3.11 -m venv .venv-camera'
  printf '%s\n' '.venv-camera/bin/pip install -r camera/requirements.txt'
  exit 1
fi
exec "$base/.venv-camera/bin/python" "$base/camera/app.py" --runtime "$base/runtime" "$@"
