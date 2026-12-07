#!/usr/bin/env bash
# Four actual Cooja runs, no mocks, strict command/state/ACK verification.
set -eu
base=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
contiki_dir=${1:-"$HOME/contiki"}
contiki_dir=$(CDPATH= cd -- "$contiki_dir" && pwd)
jar="$contiki_dir/tools/cooja/dist/cooja.jar"
if [ ! -f "$jar" ]; then
  printf '%s\n' 'Build Cooja first: cd CONTIKI/tools/cooja && ant jar_cooja'
  exit 1
fi
out=${2:-"$base/results/smoke_$(date +%Y%m%d_%H%M%S)"}
mkdir -p "$out"
out=$(CDPATH= cd -- "$out" && pwd)
flags=()
major=$(gcc -dumpversion | cut -d. -f1)
if [ "$major" -ge 10 ]; then flags=(--modern-gcc); fi
for topology in 1hop multihop; do
  for load in 0 20; do
    run="$out/${topology}_load${load}"
    mkdir -p "$run"
    python3 "$base/tools/make_scenario.py" --topology "$topology" --load "$load" \
      --trials 30 --seed 101 --contiki "$contiki_dir" "${flags[@]}" --output "$run/scenario.csc"
    printf 'Running %s\n' "$run"
    if ! (cd "$run" && java -Xmx1024m -jar "$jar" -nogui="$run/scenario.csc" \
        -contiki="$contiki_dir" -external_tools_config="$base/tools/cooja-local.config" > console.log 2>&1); then
      printf 'FAILED: inspect %s/console.log\n' "$run";exit 1
    fi
    python3 "$base/tools/verify_number_log.py" "$run/COOJA.testlog"
    python3 "$base/tools/verify_integration.py" "$run/COOJA.testlog" --topology "$topology"
  done
done
python3 "$base/tools/summarize.py" "$out/*/COOJA.testlog" --output "$out/summary.csv"
printf 'COOJA SMOKE PASS: %s\n' "$out"
