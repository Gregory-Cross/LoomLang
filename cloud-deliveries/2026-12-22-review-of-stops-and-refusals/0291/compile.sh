#!/bin/bash
# bash compile.sh RUNTIME_FOLDER FRAGMENT WORK : integrate, and compile with no diagnostic allowed. Prints counts.
set -eu
R=$1; X=$2; W=$3; H=$(cd "$(dirname "$0")" && pwd)
python3 -B "$H/integrate.py" "$R/a1_runtime.c" "$X" "$W/new.c"
echo "lines of the runtime $(wc -l <"$R/a1_runtime.c"), after integration $(wc -l <"$W/new.c")"
B="-std=c11 -D_GNU_SOURCE -DLOOM_A1 -DA1_DEPTH=10000 -DA1_RECORD_BYTES=100000000 -I$H/stub -I$R -Wall -Wextra"
for e in "-DLOOM_A2 -DLOOM_A3" "-DLOOM_A2 -DLOOM_A3 -DA1_DEVELOPMENT=1" "-DLOOM_A2" ""; do for o in -O0 -O2; do
  for f in "$R/a1_runtime.c" "$W/new.c"; do
    gcc $B $e $o -c "$f" -o "$W/t.o" 2>"$W/t.log" && s=ok || s=FAILED
    echo "$(basename "$f") [$e $o] $s, diagnostics $(grep -c 'warning:\|error:' "$W/t.log" || true), code $(objdump -d "$W/t.o" | tail -n +4 | sha256sum | cut -c1-12)"
  done; done; done
gcc $B -DLOOM_A2 -DLOOM_A3 -Wshadow -Wconversion -Wpedantic -c "$W/new.c" -o "$W/t.o" 2>&1 | grep 'warning:' | sed 's|.*/||' >"$W/new.strict" || true
gcc $B -DLOOM_A2 -DLOOM_A3 -Wshadow -Wconversion -Wpedantic -c "$R/a1_runtime.c" -o "$W/t.o" 2>&1 | grep 'warning:' | sed 's|.*/||' >"$W/old.strict" || true
echo "with -Wshadow -Wconversion -Wpedantic: today $(wc -l <"$W/old.strict"), new $(wc -l <"$W/new.strict")"
cut -d: -f4- "$W/new.strict" | sort | uniq -c
