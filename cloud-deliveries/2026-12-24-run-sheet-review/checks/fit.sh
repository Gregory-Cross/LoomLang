#!/bin/bash
# fit.sh MAIN-CLONE T3 T4 P Q WORK : the two patches on main, after the three installs, after edition 4, and before all of them
O=$(cd $(dirname $0)/..; pwd); M=$1 T3=$2 T4=$3 P=$4 Q=$5 W=$6; rm -rf $W/fit-*
put() { for x in "$@"; do git apply --index $x && n=$((n+1)) || echo "FAILS $x"; done; }
new() { git clone -q $1 $W/fit-$2; cd $W/fit-$2; git checkout -q $3 2>/dev/null; git config user.name Claude; git config user.email noreply@anthropic.com; n=0; }
end() { git commit -q -m x; echo "$1: $n patches apply, tree $(git rev-parse HEAD^{tree})"; }
new $M main c6ef29ca759246421c4fe2946d47aae9620f1528; put $O/patches/*.patch; end "on main"
new $T3 three HEAD; put $O/patches/*.patch; end "after the three installs"
new $T4 four HEAD; put $O/patches/*.patch; end "after edition 4"
new $W/fit-main first HEAD; for k in 01 02 03 05 06 07 08 09 10 11 12; do put $P/$k-*.patch; done; end "sheet first, then the three installs"; n=0; put $Q/*.patch; end "and then edition 4"
