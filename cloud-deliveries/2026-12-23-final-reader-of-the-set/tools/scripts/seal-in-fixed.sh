#!/bin/sh
# seal-in.sh HERE NAME... : sealing.sh with its folder seen as /mnt, so that an ordinary user can reach it wherever it lies
H=$1; shift; mkdir -p $H/s2; exec unshare -m sh -c 'H=$1; shift; mount --bind $H /mnt; exec timeout 118 sh /mnt/scripts/sealing.sh /mnt/fixed /mnt/ref /mnt/s2 "$@"' x $H "$@"
