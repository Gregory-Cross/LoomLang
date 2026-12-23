#!/bin/sh
# usage: run.sh SOURCES M1 > RESULTS.txt     SOURCES holds a4_nat.c, a4_nat.h; M1 is compiler/m2/runtime. Binaries go to a folder that is removed.
F=$(cd "$1" && pwd); R=$(cd "$2" && pwd); cd "$(dirname "$0")" || exit 2
B=$(mktemp -d ./build.XXXXXX); B=$(cd "$B" && pwd); trap 'rm -rf "$B"' EXIT
W="-std=c11 -Wall -Wextra -Wconversion -Wsign-conversion -Wshadow -DA4_WATCH -I$F -I$R"
G=$(gcc -print-file-name=include); BARE="-std=c11 -m32 -O2 -ffreestanding -fno-stack-protector -fno-pie -no-pie -nostdlib -nostdinc -Istub -I$G -static -DBARE -I$F -I$R -DA4_WATCH"
S="driver.c $F/a4_nat.c $R/m1_nat.c"
sha256sum "$F/a4_nat.c" "$F/a4_nat.h" "$R/m1_nat.c" "$R/m1_nat.h" | sed 's|  .*/|  |'
warn() { grep -A2 "a4_nat.*warning" || echo "  no warning in a4_nat.c"; }
echo; echo "== gcc -O1, address and undefined, 64"; gcc $W -g -O1 -fsanitize=address,undefined $S -o $B/a 2>&1 | warn | sed "s|$F/||"; python3 -B oracle.py $B/a 64 full
echo; echo "== clang -O2, undefined (trap), 64"; clang $W -O2 -fsanitize=undefined -fsanitize-trap=undefined $S -o $B/b 2>&1 | warn | sed "s|$F/||"; python3 -B oracle.py $B/b 64 full | tail -1
echo; echo "== gcc -O3, 64"; gcc $W -O3 $S -o $B/c 2>/dev/null; python3 -B oracle.py $B/c 64 full | tail -1
echo; echo "== gcc -m32 -O2, without a C library, 32"; gcc $BARE -Wall -Wextra -Wconversion $S -o $B/d 2>&1 | warn | sed "s|$F/||"; python3 -B oracle.py $B/d 32 full
echo; echo "== clang -m32 -O2, undefined (trap), 32"; clang $(echo $BARE | sed "s|-I$G|-I$(clang -print-resource-dir)/include|") -Wno-unused-command-line-argument -Wno-empty-body -fsanitize=undefined -fsanitize-trap=undefined $S -o $B/e 2>&1 | head -5; python3 -B oracle.py $B/e 32 full | tail -1
echo; echo "== Windows, 64: long has 32 bits, size_t 64. Compiled only, NOT RUN"
clang --target=x86_64-pc-windows-msvc -std=c11 -ffreestanding -fsyntax-only -Wall -Wextra -Wconversion -Wshorten-64-to-32 -I$F -I$R $F/a4_nat.c && echo "  no warning"
echo; echo "== how often the rare lines of the division ran (gcov)"; (cd $B && gcc -std=c11 -O0 --coverage -DA4_WATCH -I$F -I$R -c $F/a4_nat.c -o a4.o && gcc -std=c11 --coverage -DA4_WATCH -I$F -I$R ../driver.c a4.o $R/m1_nat.c -o g && python3 -B ../oracle.py ./g 64 full | tail -1; gcov -b a4.o >/dev/null 2>&1; grep -E "return A4_CAPACITY|carry=0;|UINT32_MAX : head|--g;|branch  0.*|#####" a4_nat.c.gcov | grep -v branch | cut -c1-150)
echo; echo "== a shift that does not belong to x"; gcc -DSHOW=0 -I$F -I$R demo_shift.c $F/a4_nat.c $R/m1_nat.c -o $B/s && $B/s; gcc -g -fsanitize=address -DSHOW=1 -I$F -I$R demo_shift.c $F/a4_nat.c $R/m1_nat.c -o $B/s && $B/s 2>&1 | grep -E "^READ|#[01] " | head -3 | sed 's| 0x[0-9a-f]*||g; s|in \([a-z_0-9]*\) .*/|in \1 |'
echo; echo "== the proposed replacements (fix.py)"; python3 -B fix.py $F $B/fixed.c; gcc $W -g -O1 -fsanitize=address,undefined driver.c $B/fixed.c $R/m1_nat.c -o $B/f 2>&1 | grep -A2 "fixed.*warning"; python3 -B oracle.py $B/f 64 full fixed | grep -E "NOTE|DIFF|cases"
gcc -g -fsanitize=address -DSHOW=1 -I$F -I$R demo_shift.c $B/fixed.c $R/m1_nat.c -o $B/s && $B/s
echo; echo "== planted faults"; python3 -B plants.py $F $R $B
echo; echo "== decimal digits of a shifted 1, gcc -O2"; gcc -O2 -I$F -I$R demo_decimal.c $F/a4_nat.c $R/m1_nat.c -o $B/t && $B/t
echo; echo "== subtraction that gives 0"; gcc -I$R demo_sub.c $R/a1_nat.c -o $B/u && $B/u
