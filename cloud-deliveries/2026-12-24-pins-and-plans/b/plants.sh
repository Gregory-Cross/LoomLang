#!/bin/sh
# plants.sh TREE : four faults in the comparer, one at a time; pairs.py --twin or the kept test must show each. TREE is a scratch copy.
set -u; here=$(cd "$(dirname "$0")" && pwd); base=$(mktemp -d)
one() {  # title, python expression on the text s
  t=$(mktemp -d "$base/XXXX"); mkdir -p "$t/reference"; cp -r "$1/compiler" "$t/"; 
  python3 - "$t/compiler/m2/development/stream_compare.py" "$3" "$4" <<'P'
import sys; p, a, b = sys.argv[1:]; s = open(p).read(); assert s.count(a) == 1, a; open(p, "w").write(s.replace(a, b))
P
  kept=$(cd "$t" && python3 -B compiler/m2/development/stream_compare_test.py 2>&1 | tail -1)
  python3 -B "$here/pairs.py" "$t" --twin | grep -v 'whole record' | grep -c 'stream: agreement' > "$t/n"
  whole=$(python3 -B "$here/pairs.py" "$t" --twin | grep 'whole record' | grep -E '^(stop|report)' | grep -c 'stream: agreement')
  echo "$2: kept test: $kept; changed records called agreement: $(cat "$t/n") kinds (healthy: 6); whole stops or reports called agreement: $whole (healthy: 0)"
}
one "$1" "a stop counts" "return self.complete and not (self.stop or self.reported)" "return self.complete and not self.reported" &
one "$1" "a report counts" "return self.complete and not (self.stop or self.reported)" "return self.complete and not self.stop" &
wait
one "$1" "an unfinished stream counts" 'if not ending.complete:' 'if False:' &
one "$1" "finished doesn't ask for the end" "return self.complete and not (self.stop or self.reported)" "return not (self.stop or self.reported)" &
wait; rm -rf "$base"
