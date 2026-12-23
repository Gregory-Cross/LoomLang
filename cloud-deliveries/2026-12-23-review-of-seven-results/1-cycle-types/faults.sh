#!/bin/bash
# usage: faults.sh LEAN RESULT-FOLDER NEW-SCRATCH. Each planted fault must stop the build or show in the axioms.
L=$1; R=$2; W=$3; H=$(dirname "$(readlink -f "$0")"); mkdir "$W" || exit 1
one(){ # name file old new
 cp -r "$R" "$W/$1.src"; python3 - "$W/$1.src/$2" "$3" "$4" <<'P'
import sys
f,a,b=sys.argv[1:];t=open(f).read();assert t.count(a)==1,(f,a,t.count(a));open(f,"w").write(t.replace(a,b))
P
 echo "--- $1: $2"; python3 -B "$H/build.py" "$L" "$W/$1.src" "$R/BUILD-ORDER.txt" "$W/$1" 2>&1 | sed "s#$W#W#g" | grep -E "^FAIL|^built|sorryAx" | cut -c1-230 | grep -E "FAIL|built|FullProof|cycle_type_equal|orbit_count_law"; }
one key_sign Construct.lean "(1,-Int.ofNat r,-Int.ofNat m,Int.ofNat id)" "(1,-Int.ofNat r,Int.ofNat m,Int.ofNat id)"
one maj_from_1 Construct.lean "majScan none 0 w" "majScan none 1 w"
one bit_wrong Construct.lean "| .a _ _ => false" "| .a _ _ => true"
one false_lemma orbit-helper/OrbitBasics.lean "(orbitList p m x).length=m :=" "(orbitList p m x).length=m+1 :="
one sorry_planted orbit-helper/BlocksCount.lean "namespace Construct" "namespace Construct
theorem planted : ∀ n:Nat, n=n+0 := by sorry"
one sorry_used orbit-helper/OrbitCountLawProof.lean "  exact h
" "  sorry
"
