#!/usr/bin/env bash
# Camera and simulator run locally on the same Linux machine/VM.
set -eu
base=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
contiki_dir=${1:-"$HOME/contiki"}
contiki_dir=$(CDPATH= cd -- "$contiki_dir" && pwd)
jar="$contiki_dir/tools/cooja/dist/cooja.jar"
if [ ! -f "$jar" ]; then (cd "$contiki_dir/tools/cooja" && ant jar_cooja); fi
mkdir -p "$base/runtime"
python3 "$base/tools/make_scenario.py" --input camera --topology multihop \
  --load 0 --contiki "$contiki_dir" --output "$base/demo_camera.csc"
printf '%s\n' 'Open a second Linux terminal: bash tools/run_camera_32bit.sh --camera 0 (i686) OR bash tools/run_camera.sh (64-bit)'
# Cooja classic reads quickhelp.txt relative to the working directory.
cooja_dir="$contiki_dir/tools/cooja"
workdir="$cooja_dir"
if [ -d "$cooja_dir/build" ]; then workdir="$cooja_dir/build"; fi
for d in "$cooja_dir/build" "$cooja_dir/config" "$cooja_dir"; do
  if [ -f "$d/quickhelp.txt" ]; then workdir="$d"; break; fi
done
cd "$workdir"
# -quickstart MUST be the first application argument after the jar.
exec java -Xmx1024m -Dbtl.camera.dir="$base/runtime" -jar "$jar" \
  -quickstart="$base/demo_camera.csc" -contiki="$contiki_dir" \
  -external_tools_config="$base/tools/cooja-local.config"
