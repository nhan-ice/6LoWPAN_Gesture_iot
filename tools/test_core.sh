#!/usr/bin/env bash
set -eu
base=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
test_dir=$(mktemp -d)
trap 'rm -rf "$test_dir"' EXIT
gcc -std=c99 -Wall -Wextra -Werror -O2 -I"$base/firmware" \
  "$base/tests/test_core.c" "$base/firmware/gesture.c" \
  "$base/firmware/gesture-data.c" "$base/firmware/light-model.c" \
  -o "$test_dir/test_core"
"$test_dir/test_core" "${1:-10}"
