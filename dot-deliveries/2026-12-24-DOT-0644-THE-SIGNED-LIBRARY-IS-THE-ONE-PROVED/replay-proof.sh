#!/bin/sh
# usage: replay-proof.sh CARD_DIR NEW_STAGE LEAN_EXECUTABLE LOCK DELIVERY_DIR
set -eu
Q="$1";W="$2";L="$3";LOCK="$4";D="$5"
mkdir -p "$W"
python3 -B "$D/stage644.py" "$W" "$Q"
cp "$D"/SignedMath.lean "$D"/SignedGraph.lean "$W/"
sh "$D/lean.sh" "$Q" "$W" "$L" "$LOCK"
cp "$D"/SignedPrices.lean "$D"/SignedDivide644.lean "$D"/SignedCalls644.lean "$D"/Prefix4.lean "$D"/Client644.lean "$D"/GraphDump644.lean "$D"/GraphDumpClient644.lean "$D"/ActualReader644.lean "$D"/LibraryStart.json "$W/"
export LEAN_PATH="$W/olean:$W" LEAN_NUM_THREADS=1
job(){ flock -w180 "$LOCK" sh -c 'ulimit -v 8388608; ulimit -c 0; exec timeout 150 "$@"' sh "$L" -j1 -s65536 "$@"; }
cd "$W"
for m in SignedPrices SignedDivide644 SignedCalls644 Prefix4 Client644; do job -o "$W/olean/$m.olean" "$m.lean"; done
job --run GraphDump644.lean >library-frame-replayed.txt
job --run GraphDumpClient644.lean >client-frame-replayed.txt
cmp "$D/LIBRARY-FRAME.txt" library-frame-replayed.txt
cmp "$D/CLIENT-FRAME.txt" client-frame-replayed.txt
mkdir -p "$W/olean/LoomE4/Names"
cd "$W/reference/lean/E4"
for m in Names/Named Decode; do job -o "$W/olean/LoomE4/$m.olean" "LoomE4/$m.lean"; done
cd "$W"
job --run ActualReader644.lean
