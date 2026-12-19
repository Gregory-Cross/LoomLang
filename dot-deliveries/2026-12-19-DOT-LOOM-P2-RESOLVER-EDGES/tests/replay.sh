#!/usr/bin/env bash
# Run in a new cloud scratch directory with the pinned LoomLang checkout at base/.
set -euo pipefail
ulimit -v 1048576
out=${1:?path to this delivery folder}
witness=${2:-}
pin=59ef6266349dd11985c4d234f4d8b16f2762df45
file=compiler/m2/machine/calls.py
probe="$out/tests/test_resolver_0082.py"
tmp=$(mktemp -d -p . replay-0082.XXXXXX)
test "$(git -C base rev-parse HEAD)" = "$pin"
test -z "$(git -C base status --porcelain)"
clock() { date -u +%FT%TZ; }
echo "Started $(clock)"
python --version
git --version
printf 'Platform '; uname -sm
echo "virtual address limit $(ulimit -v) KiB"
git -C base archive HEAD | tar -x -C "$tmp"
forward=$(realpath "$out/FORWARD.diff")
reverse=$(realpath "$out/REVERSE.diff")
(
  cd "$tmp"
  git apply --check "$forward"
  git apply "$forward"
)
cmp "$tmp/$file" "$out/postimage/$file"
if diff -qr --exclude=.git base "$tmp" > "$tmp.changes"; then
  exit 1
else
  test "$?" -eq 1
fi
test "$(cat "$tmp.changes")" = "Files base/$file and $tmp/$file differ"
echo "Forward diff exact; calls.py only."
wargs=()
if [[ -n "$witness" ]]; then wargs=(--witness-dir "$witness"); fi
expect_failed() {
  local title="$1" capture="$2" status
  shift 2
  set +e
  "$@" > "$capture" 2>&1
  status=$?
  set -e
  test "$status" -eq 1
  echo "$title: expected status 1 at $(clock)"
}
expect_failed baseline "$tmp.baseline-red" python -B "$probe" --repo base \
  GraphControls.test_empty_tuple_graph GraphControls.test_nullary_graph
test "$(grep -cx 'ValueError: Read form' "$tmp.baseline-red")" -eq 2
test "$(grep -cx 'ValueError: Read zero arity outside A-1' "$tmp.baseline-red")" -eq 2
echo "Baseline: both profiles refuse both original graph shapes at Read with the intended diagnostics."
python -B "$probe" --repo "$tmp" "${wargs[@]}"
expect_failed tuple-mutation "$tmp.tuple-red" python -B "$probe" --repo "$tmp" --mutate tuple \
  GraphControls.test_empty_tuple_graph
expect_failed arity-mutation "$tmp.arity-red" python -B "$probe" --repo "$tmp" --mutate arity \
  GraphControls.test_nullary_graph
for n in tuple arity; do
  test "$(grep -c '^AssertionError:' "$tmp.$n-red")" -eq 2
  grep -Fxq 'FAILED (failures=2)' "$tmp.$n-red"
done
echo "Mutations: stripped tuple tag and phantom formal both fail due to wrong full graph, in both profiles."
for program in call_shapes.py test_a1_import.py test_a1_recording.py; do
  echo "Unmodified $program baseline and patched, started $(clock)"
  python -B "base/compiler/m2/development/$program" > "$tmp.before" 2>&1
  python -B "$tmp/compiler/m2/development/$program" > "$tmp.after" 2>&1
  if [[ "$program" == call_shapes.py ]]; then
    cmp "$tmp.before" "$tmp.after"
    printf 'Byte-identical named control results: '; wc -l < "$tmp.after"
    sha256sum < "$tmp.after"
  else
    grep '^Ran ' "$tmp.before" | cut -d' ' -f2-3
    grep '^Ran ' "$tmp.after" | cut -d' ' -f2-3
    grep -Fxq 'OK' "$tmp.before"
    grep -Fxq 'OK' "$tmp.after"
  fi
done
python -B - "$tmp/$file" <<'PY'
from pathlib import Path
import sys
for path in (Path('base/compiler/m2/machine/calls.py'), Path(sys.argv[1])):
    raw = path.read_bytes()
    raw.decode("utf-8")
    assert not raw.startswith(b"\xef\xbb\xbf") and b"\r" not in raw and raw.endswith(b"\n")
    compile(raw, path.name, "exec")
PY
echo "Both calls.py files parse as Python and retain UTF-8/LF without BOM."
(
  cd "$tmp"
  git apply --check "$reverse"
  git apply "$reverse"
)
cmp "$tmp/$file" "base/$file"
diff -qr --exclude=.git base "$tmp"
echo "Reverse diff restored the entire pinned checkout byte for byte."
echo "Output clock $(clock)"
