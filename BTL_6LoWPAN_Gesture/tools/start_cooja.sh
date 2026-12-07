#!/usr/bin/env bash
set -eu
base=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
contiki_dir=${1:-"$HOME/contiki"}
contiki_dir=$(CDPATH= cd -- "$contiki_dir" && pwd)
scenario=${2:-"$base/demo_numbers.csc"}
scenario=$(readlink -f "$scenario")
jar="$contiki_dir/tools/cooja/dist/cooja.jar"
if [ ! -f "$jar" ]; then
  (cd "$contiki_dir/tools/cooja" && ant jar_cooja)
fi
# Cooja classic reads quickhelp.txt relative to the working directory.
cooja_dir="$contiki_dir/tools/cooja"
workdir="$cooja_dir"
if [ -d "$cooja_dir/build" ]; then workdir="$cooja_dir/build"; fi
for d in "$cooja_dir/build" "$cooja_dir/config" "$cooja_dir"; do
  if [ -f "$d/quickhelp.txt" ]; then workdir="$d"; break; fi
done
cd "$workdir"
# -quickstart MUST be the first application argument after the jar.
exec java -Xmx1024m -jar "$jar" -quickstart="$scenario" \
  -contiki="$contiki_dir" -external_tools_config="$base/tools/cooja-local.config"
