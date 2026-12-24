"""six.py TREE : eight of the 52 records, against values worked out by hand from the page before the stored records were read."""
import json,lzma,sys
R={}
for l in lzma.open(sys.argv[1]+"/compiler/m2/editions/E4/tests/records.jsonl.xz","rt",encoding="utf-8",newline="\n"):
    n,o,t=json.loads(l); R[n,o]=[json.loads(x) for x in t.split("\n") if x]
# name: event lines, phase, requested, deficits, paid, holds reached, holds released, phases, projection's stop
H={"meets-sub-commit-construction":(4,"ConstructionCheck",[31,3],[0,1],[3,0],[[31,0]],[[31,0]],"Quote WorkCheck WorkHold SizePass ConstructionCheck Release",{"axis":"construction"}),
"meets-far-hold-construction":(4,"ConstructionCheck",[31,1],[0,1],[3,0],[[31,0]],[[31,0]],"Quote WorkCheck WorkHold ConstructionCheck Release",{"axis":"construction"}),
"meets-wrong-sub-hold-work":(4,"WorkCheck",[5,0],[1,0],[3,0],[],[],"Quote WorkCheck",{"axis":"work"}),
"meets-ruled-call-commit-no-rule":(3,"Commit",[1,0],[0,0],[3,0],[[1,0]],[],"Quote WorkCheck FullHold Stage Commit",{"cause":"why"}),
"meets-case-commit-construction":(3,"PairCheck",[5,2],[0,1],[2,0],[],[],"Quote PairCheck",{"axis":"construction"}),
"meets-compare-same-before-both":(4,"HostStop",None,None,[3,0],[],[],"",{"cause":"why"}),
"meets-funded-hold-construction":(4,"ConstructionCheck",[85,7],[0,1],[3,0],[[85,0]],[[85,0]],"Quote WorkCheck WorkHold SizePass ConstructionCheck Release",{"axis":"construction"}),
"meets-certified-commit-work":(4,"WorkCheck",[None,None],[None,None],[3,0],[],[],"Quote WorkCheck",{"axis":"work"})}
bad=0
for n,h in H.items():
    for o in ("ordinary","linked-exact"):
        r=R[n,o]; e=[x for x in r if x["kind"]=="private-event"]; l=e[-1]; p=r[-1]["projection"]
        got=(len(e),l["phase"],l["requested"],l["deficits"],l["committed_pair"],l["holds_reached"],l["holds_released"]," ".join(f["phase"] for f in l["fragments"]),p["stop"])
        extra=[x["kind"] for x in r[:-1] if x["kind"]!="private-event"]
        ok=got==h and not {"result","failure"}&set(p) and not extra; bad+=not ok; print("ok " if ok else "BAD",n,o,"" if ok else (got,h,extra))
sys.exit(bad>0)
