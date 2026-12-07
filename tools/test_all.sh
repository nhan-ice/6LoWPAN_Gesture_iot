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
"$py" "$base/tests/test_camera_timing.py"
"$py" "$base/tests/test_ai_mailbox.py"
"$py" "$base/tests/test_legacy_bridge.py"
"$py" "$base/tests/test_cooja_view.py"
if "$py" -c 'import numpy' >/dev/null 2>&1; then
  "$py" "$base/tests/test_window_layout.py"
else
  printf '%s\n' 'SKIP Python 3 camera layout fixture: NumPy is not installed in the bridge environment'
fi
# The i686 worker uses system Python 2.7 + NumPy; test its tracking there.
tracking_py="$py"
if [ -x /usr/bin/python2.7 ]; then tracking_py=/usr/bin/python2.7; fi
"$tracking_py" "$base/tests/test_fullframe_tracking.py"
"$py" "$base/tests/test_scenarios.py"
if command -v node >/dev/null 2>&1; then
  node "$base/tests/test_metrics.js"
  node "$base/tests/test_camera_latency.js"
  node "$base/tests/test_camera_dashboard_model.js"
  node "$base/tests/test_camera_view.js"
  node "$base/tests/test_camera_local.js"
else printf '%s\n' 'SKIP optional metrics fixture: Node.js is not installed'; fi
printf '%s\n' 'HOST TESTS PASS (run tools/run_smoke.sh for actual Cooja networking)'
