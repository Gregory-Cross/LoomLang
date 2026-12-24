#!/bin/bash
# series.sh REPOSITORY P NEW : the twelve commits in a new clone, each patch checked by itself; prints the tree after each
R=$1; P=$(realpath $2); N=$3; git clone -q $R $N; cd $N; git config user.name Claude; git config user.email noreply@anthropic.com; git checkout -q -B main 875e89adacfd5bb1d9f25c46ac66f5e5d81348d2
for k in 01 02 03 04 05 06 07 08 09 10 11 12; do for f in $P/$k-*.patch; do git apply --check --index $f && git apply --index $f || echo "FAILS $f"; done; git commit -q -F $P/$k.msg; echo "$k $(git rev-parse HEAD^{tree})"; done
