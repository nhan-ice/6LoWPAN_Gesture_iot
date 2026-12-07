#!/usr/bin/env bash
set -u
contiki_dir=${1:-"$HOME/contiki"}
printf 'Contiki directory: %s\n' "$contiki_dir"
if [ ! -f "$contiki_dir/apps/er-coap/er-coap-engine.h" ]; then
  printf '%s\n' 'ERROR: This package requires Contiki classic with apps/er-coap.'
  printf '%s\n' 'Contiki-NG uses different APIs. Do not mix the two.'
  exit 1
fi
printf '%s\n' 'Classic CoAP API: found'
missing=0
for command in gcc make java javac ant python3; do
  if command -v "$command" >/dev/null 2>&1; then command -v "$command"; else printf 'MISSING: %s\n' "$command"; missing=1; fi
done
java -version 2>&1
printf '%s\n' 'Integrated package uses native Cooja motes and host GCC. No MSP430 compiler is required.'
printf '%s\n' 'Classic Cooja normally uses the Java supplied with Instant Contiki (Java 7/8).'
printf '%s\n' 'Do not upgrade Java or switch to Contiki-NG merely to run this project.'

exit "$missing"
