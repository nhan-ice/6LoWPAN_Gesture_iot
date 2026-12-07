#!/usr/bin/env bash
set -eu
base=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
bash "$base/tools/test_core.sh"
test_dir=$(mktemp -d)
trap 'rm -rf "$test_dir"' EXIT
flags=()
if [ "${SANITIZE:-0}" = 1 ]; then flags=(-fsanitize=address,undefined -fno-omit-frame-pointer); fi
gcc -std=c99 -Wall -Wextra -Werror -O1 -g ${flags[@]+"${flags[@]}"} -I"$base/firmware" \
  "$base/tests/test_protocol.c" "$base/firmware/command-protocol.c" \
  "$base/firmware/light-model.c" "$base/firmware/gesture.c" \
  "$base/firmware/gesture-data.c" -o "$test_dir/test_protocol"
"$test_dir/test_protocol"
gcc -std=c99 -Wall -Wextra -Werror -O1 -g ${flags[@]+"${flags[@]}"} -I"$base/firmware" \
  "$base/tests/test_finger_stream.c" "$base/firmware/finger-stream.c" -o "$test_dir/test_finger_stream"
"$test_dir/test_finger_stream"
py="$base/.venv-camera/bin/python"
if [ ! -x "$py" ]; then py=python3; fi
"$py" "$base/tests/test_camera.py"
"$py" "$base/tests/test_scenarios.py"
if command -v node >/dev/null 2>&1; then node "$base/tests/test_metrics.js";
else printf '%s\n' 'SKIP optional metrics fixture: Node.js is not installed'; fi
printf '%s\n' 'HOST TESTS PASS (run tools/run_smoke.sh for actual Cooja networking)'
