#!/bin/bash
# bash build.sh RUNTIME_FOLDER FRAGMENT WORK NAME [MUTANT] [more flags of the compiler] : one harness WORK/NAME, whose new side is the fragment, or a mutant
set -eu
R=$1; X=$2; W=$3; N=$4; M=${5:-}; shift; shift; shift; shift; [ $# -gt 0 ] && shift
H=$(cd "$(dirname "$0")" && pwd); O=$W/build-$N; mkdir -p "$O"
B="-std=c11 -D_GNU_SOURCE -DLOOM_A1 -DLOOM_A2 -DLOOM_A3 -DA1_DEPTH=10000 -DA1_RECORD_BYTES=100000000 -I$H/stub -I$R -I$H -Wall -Wextra -g -ffunction-sections -fdata-sections $*"
python3 -B "$H/integrate.py" "$R/a1_runtime.c" "$X" "$O/new.c" $M
E=-DWITH_ORDER; case "$M" in today:*) E=;; esac
cc_side() { gcc $B "-DRUNTIME=\"$1\"" "-DSIDE(x)=$2_##x" $3 -c "$H/side.c" -o "$O/$2.o"; objcopy --keep-global-symbol=$2_check --keep-global-symbol=$2_run --keep-global-symbol=$2_numerals --keep-global-symbol=$2_place "$O/$2.o"; }
cc_side "$R/a1_runtime.c" today ""; cc_side "$O/new.c" new "$E"
for f in "$H/stubs.c" "$H/${MAIN:-check}.c" "$R/a1_nat.c" "$R/m1_nat.c"; do gcc $B -c "$f" -o "$O/$(basename "$f" .c).o"; done
gcc $* -Wl,--gc-sections "$O"/today.o "$O"/new.o "$O"/stubs.o "$O"/${MAIN:-check}.o "$O"/a1_nat.o "$O"/m1_nat.o -o "$W/$N" 2>"$O/link.log" || { head -20 "$O/link.log"; exit 1; }
