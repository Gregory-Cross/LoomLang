. "$(dirname "$0")/env.sh"; cd "$(dirname "$0")"
go() { n=$1; shift; timeout 170 python3 textruns.py "$@" > ../logs/text-$n.txt 2>&1 || echo "$n: exit $?"; }
for cc in gcc clang; do export CC_NAME=$cc TAG=$cc
go $cc-64-all 64 31 8 all 0,1,2,3,5,8
go $cc-4-all 4 32 8 all 1,2,3,4,5
go $cc-4-deep 4 33 6 deep2,deep3,deep4,tail2,tail3,tail4 1,2,3,9
go $cc-64-deep 64 34 4 deep62,deep63,deep64,tail62,tail63 1,2,3
go $cc-64-sum 64 35 3 sum 61,62,63,64
go $cc-64-own 64 36 10 own
go $cc-3-own 3 37 10 own
for s in 0 1; do go $cc-64-set$s 64 38 6 set:$s/2; go $cc-3-set$s 3 39 4 set:$s/2; done
done
export CC_NAME=gcc TAG=dev MODE=development; go dev-4-all 4 40 6 all 1,2,3,4; go dev-64-all 64 41 4 all 0,1,2,3,5
