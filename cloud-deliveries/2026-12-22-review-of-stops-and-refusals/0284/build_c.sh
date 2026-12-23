#!/bin/sh
# usage: build_c.sh REPOSITORY AUTHOR_WIDTH_C_TEXT SCRATCH
set -u; H=$(cd "$(dirname "$0")" && pwd); R=$1/compiler/m2/runtime; W=$2; S=$3
F="-std=c11 -O1 -g -Wall -Wextra -fsanitize=address,undefined -fno-sanitize-recover=undefined -I$R"
run() { n=$1; w=$2; shift 2; cp "$w" "$S/$n.h"
  gcc $F -Wno-unused-function "$@" "-DWIDTH_TEXT=\"$S/$n.h\"" "$H/test_width.c" $R/a1_nat.c $R/m1_nat.c -o "$S/$n" 2>"$S/$n.warn"; echo "== $n: compile $?, warnings $(grep -c warning "$S/$n.warn")"
  "$S/$n" 2>&1 | grep -v "^ *#\|^=\|^$\|^SUMMARY\|0x" | head -12; }
cp "$W" "$S/text.c"; for c in gcc clang; do $c -std=c11 -Wall -Wextra -Wpedantic -Wconversion -Wshadow -I$R -c "$S/text.c" -o "$S/text.o" && echo "$c, text alone: no error" ; done
run plain "$W"
P="-DHELPER_ONLY"
sed 's/size_t u = 0;/size_t u = 1;/' "$W" >"$S/f1"; run plant-count-off-by-one "$S/f1" $P
sed 's/j < 32/j < 31/' "$W" >"$S/f2"; run plant-31-digits "$S/f2" $P
sed 's/u+1, u}/u, u}/' "$W" >"$S/f3"; run plant-work-short "$S/f3" $P
sed 's/q->u != expected.u || //' "$W" >"$S/f4"; run plant-no-check-of-u "$S/f4" $P
sed 's/z->limbs != NULL || //; s/ || z->count != 0//' "$W" >"$S/f5"; run plant-staging-in-use "$S/f5" $P
sed 's/a == 0 || //' "$W" >"$S/f6"; run plant-zero-accepted "$S/f6" $P
run plant-A1-carry-lost "$W" -DA1_PLANT_A1
run plant-A2-borrow-lost "$W" -DA1_PLANT_A2
run plant-A3-no-floor "$W" -DA1_PLANT_A3
run plant-A4-price "$W" -DA1_PLANT_A4
