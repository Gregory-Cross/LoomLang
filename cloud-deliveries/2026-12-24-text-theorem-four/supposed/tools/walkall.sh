# usage: walkall.sh CC RUNS SEEDS... ; programs with calls of the edition's set (slices), then own.py's five
. "$(dirname "$0")/env.sh"; cd "$(dirname "$0")"; export CC_NAME=$1; RUNS=$2; shift 2
for s in "$@"; do ONLY='"call"' TAG=$CC_NAME timeout 170 python3 nextruns.py production 4 $s $RUNS > ../logs/walk-$CC_NAME-$s.txt 2>&1; done
