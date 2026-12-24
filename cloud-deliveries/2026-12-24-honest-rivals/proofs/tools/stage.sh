#!/bin/bash
# stage.sh E4TREE INPUTS DELIVERY OUT : the base Lean tree + the older shelf patches B names + B's files
set -e
E4=$1; I=$2; D=$3; O=$4; rm -rf "$O"; mkdir -p "$O/reference"; cp -r "$E4/reference/lean" "$O/reference/lean"
P=$I/cloud-deliveries/2026-12-24-three-proofs-read
for f in $P/clean/0[1-6]-*.patch $P/series/0[234]-*.patch; do
  python3 -I - "$f" "$O" <<'Y'
import sys,subprocess
from pathlib import Path
t=Path(sys.argv[1]).read_text();p=''.join('diff --git '+x for x in t.split('diff --git ')[1:] if x.startswith('a/reference/lean/'))
r=subprocess.run(['patch','-p1','--batch','--forward'],cwd=sys.argv[2],input=p,text=True,capture_output=True);print(Path(sys.argv[1]).name,r.returncode)
if r.returncode:print(r.stdout,r.stderr)
sys.exit(r.returncode)
Y
done
L=$O/reference/lean; mkdir -p $L/E4-shelf/Shelf4
for n in Meaning Reading; do sed 's/LoomE3/LoomE4/g; s/Shelf\.Meaning/Shelf4.Meaning/g' $L/E3-shelf/Shelf/$n.lean > $L/E4-shelf/Shelf4/$n.lean; done
for m in Read596 MaskMath Network Permutation FindMath NetProgram NetSem NetInput NetRun NetMain NetComplete GraphDump600; do cp $D/$m.lean $L/E4-shelf/; done
