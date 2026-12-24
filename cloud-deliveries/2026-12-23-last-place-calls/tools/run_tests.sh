#!/bin/bash
# run_tests.sh TREE OUT EVALUATOR [NAME...]   OUT must be new. Two tests at a time, each under timeout 600.
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
[ $# -ge 3 ] || { echo "usage: run_tests.sh TREE OUT EVALUATOR [NAME...]" >&2; exit 64; }
T=$(realpath "$1"); O=$(realpath -m "$2"); EV=$(realpath "$3"); shift 3
[ -e "$O" ] && { echo "$O exists" >&2; exit 64; }
mkdir -p "$O/work" "$O/tmp" "$O/lines"
ALL="a1_analysis a1_case a1_jumps a1_jumps-starts a1_jumps-twins a1_rules a1_rules-starts a1_rules-twins a4_set a4_compared a4_ends a4_ends-reference a1_compared a1_deep
e3_stops-1 e3_stops-2 e3_stops-3 e3_shared e3_offer e3_offer-emitter runtime_finds a1_order a1_form a1_kinds a1_log profile_names profile_names-reference
a1_frames bundle_files plan_runs form_values export_shapes a2_record arm_shapes call_shapes choice_shapes rule_shapes reader_movslq
stream_compare_test test_a1_import test_a1_recording p2_e4 p2_gate p2_receive p2_receive_e3 p2_runs p2_verify resolution_capture compare_controls"
export T O EV HERE PYTHONDONTWRITEBYTECODE=1 LOOM_EVALUATOR=$EV LOOM_TREE=$T
one(){
  n=$1; M=$T/compiler/m2; D=$M/development; W=$O/work/$n; base=${n%-starts}; base=${base%-twins}; base=${base%-reference}; base=${base%-emitter}
  case $base in e3_stops-*) base=e3_stops;; esac
  case $base in p2_*) f=$M/integration/${base}_test.py;; resolution_capture) f=$M/machine/resolution_capture_test.py;; compare_controls) f=$M/compare_controls.py;; *) f=$D/$base.py;; esac
  if [ ! -f "$f" ]; then echo "$n absent: no ${f#$T/} in this tree" > "$O/lines/$n"; return 0; fi
  img="python3 -B $HERE/on_linux.py $f"
  case $n in
    a1_rules-starts|a1_jumps-starts) c="$img $W --starts";;
    a1_rules-twins|a1_jumps-twins) c="$img $W --twins";;
    e3_stops-[123]) c="$img $W --part ${n#e3_stops-}/3";;
    a4_ends-reference) c="python3 -B $f --reference $EV";;
    profile_names-reference) c="$img --reference $EV";;
    e3_offer-emitter) c="python3 -B $f --emitter";;
    a1_analysis|a1_case|a1_jumps|a1_rules|a4_set|a4_compared|a4_ends|a1_compared|a1_deep|e3_shared|e3_offer|runtime_finds|a1_order|a1_form|a1_kinds|a1_log|profile_names|a1_release|a1_offer|bundle_files) c="$img $W";;
    a1_frames) c="python3 -B $f $W";;
    a1_e3_rows) c="python3 -B $f rows";;
    *) c="python3 -B $f";;
  esac
  mkdir -p "$O/tmp/$n"; s=$(date +%s)
  (cd "$O/tmp/$n" && echo "\$ $c" > "$O/$n.log" && TMPDIR="$O/tmp/$n" timeout 600 $c >> "$O/$n.log" 2>&1 < /dev/null); x=$?
  e=$(( $(date +%s) - s ))
  echo "$n exit $x, $e s: $(tail -c 20000 "$O/$n.log" | grep -v '^[[:space:]]*$' | tail -1 | cut -c1-200)" > "$O/lines/$n"
}
export -f one
if [ $# -gt 0 ]; then names="$*"; else names="$ALL"; fi
printf '%s\n' $names | xargs -P 2 -I{} bash -c 'one {}'
(cd "$O/lines" && ls | LC_ALL=C sort | xargs cat) > "$O/summary.txt"
