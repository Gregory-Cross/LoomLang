#!/bin/sh
# plant.sh NEWTREE WORK MUTANTS OLDRESULT REFERENCE: faults in copies of the patched tree; each must make a check exit 1.
here=$(dirname "$0"); new=$1; work=$2; head -4000 "$3" > "$work/m"; head -4000 "$4" > "$work/old"
try() { # name, old text, new text, check
  rm -rf "$work/t"; mkdir -p "$work/t"; cp -r "$new/compiler" "$work/t/"
  python3 -B - "$work/t/compiler/m2/machine/a1_emit.py" "$2" "$3" <<'P' || exit 9
import sys
p,a,b=sys.argv[1:]; s=open(p,encoding="utf-8",newline="").read(); assert s.count(a)==1,(s.count(a),a); open(p,"w",encoding="utf-8",newline="").write(s.replace(a,b))
P
  if [ "$4" = truth ]; then python3 -B "$here/truth.py" "$work/t" "$work/m" "$5" > "$work/say"; code=$?
  else python3 -B "$here/run.py" "$work/t" "$work/m" "$work/r" 0 1 $6; python3 -B "$here/cmp.py" "$work/m" "$work/old" "$work/r" > "$work/say"; code=$?; fi
  echo "$1: exit $code: $(grep -E '^faults|^\{' "$work/say" | cut -c1-230)"; }
try "nothing planted" "def _prepare(" "def _prepare(" cmp "" prepare
try "the wrapper swallows the error" "            raise problem from None
        raise" "            raise problem from None
        return b'',b'',{}" cmp "" prepare
try "a right start is refused" "    try:
        return _prepare(raw,observer,mixed)" "    try:
        _outer_problem(dict(decode(raw),pool=[]))
        return _prepare(raw,observer,mixed)" cmp "" prepare
try "one byte of the offer" 'format="M2-offer-1",subject' 'format="M2-offer-2",subject' cmp "" prepare
try "one byte of the C" "'cell loom_a1_projection={0};'" "'cell loom_a1_projection={1};'" cmp "" all
try "a message with the wrong member" 'where=path+"/"+key' 'where=path+"/x"+key' truth "$5"
try "a wrong kind in a message" 'int:"number"' 'int:"string"' truth "$5"
try "a member that may be missing" '    if "reading" in d:' '    if True:' truth "$5"
