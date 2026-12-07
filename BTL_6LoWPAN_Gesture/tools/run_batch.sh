#!/usr/bin/env bash
# Run from the VM after the first GUI simulation works.
set -eu
base=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
contiki_dir=${1:-"$HOME/contiki"}
contiki_dir=$(CDPATH= cd -- "$contiki_dir" && pwd)
jar="$contiki_dir/tools/cooja/dist/cooja.jar"
if [ ! -f "$jar" ]; then
  printf '%s\n' 'Build Cooja first: cd "$CONTIKI/tools/cooja" then ant jar_cooja.'
  exit 1
fi
flags=()
major=$(gcc -dumpversion | cut -d. -f1)
if [ "$major" -ge 10 ]; then flags=(--modern-gcc); fi
stamp=$(date +%Y%m%d_%H%M%S)
out="$base/results/batch_$stamp"
mkdir -p "$out"
for topology in 1hop multihop; do
  for load in 0 5 20; do
    for seed in 101 102 103; do
      run="$out/${topology}_load${load}_seed${seed}"
      mkdir -p "$run"
      python3 "$base/tools/make_scenario.py" --topology "$topology" \
        --load "$load" --seed "$seed" --trials 120 --contiki "$contiki_dir" "${flags[@]}" \
        --output "$run/scenario.csc"
      printf 'Running %s\n' "$run"
      (cd "$run" && java -Xmx1024m -jar "$jar" -nogui="$run/scenario.csc" \
        -contiki="$contiki_dir" -external_tools_config="$base/tools/cooja-local.config" > console.log 2>&1) || printf 'Check failure in %s\n' "$run"
    done
  done
done
python3 "$base/tools/summarize.py" "$out/*/COOJA.testlog" --output "$out/summary.csv"
printf 'Batch finished: %s\n' "$out"
