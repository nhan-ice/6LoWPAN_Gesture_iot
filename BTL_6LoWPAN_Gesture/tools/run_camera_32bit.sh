#!/usr/bin/env bash
set -eu
base=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
py="$base/.venv-camera/bin/python"
if [ ! -x "$py" ]; then echo 'Existing Python 3.11 .venv-camera is required.' >&2; exit 1; fi
if ! /usr/bin/python2.7 -c 'import cv2,numpy; print("System OpenCV",cv2.__version__)'; then
  echo 'Install: sudo apt-get install python-opencv python-numpy' >&2; exit 1
fi
export OPENBLAS_NUM_THREADS="${BTL_AI_THREADS:-2}"
export OMP_NUM_THREADS="$OPENBLAS_NUM_THREADS"
exec "$py" "$base/camera/legacy_bridge.py" --runtime "$base/runtime" "$@"
