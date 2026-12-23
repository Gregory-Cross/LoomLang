"""sheet_examples.py SHEET.md OUT.json : takes the example starts out of the sheet's own text (second one: only if present)."""
import json,sys,copy
L=open(sys.argv[1],encoding="utf-8").read().split("\n"); J=[json.loads(l) for l in L if l.startswith("{")]
o={"SheetLocal":J[0]}
if len(J)>1:
    t=copy.deepcopy(J[0]); t["pool"].update({"v0":12,"five":5}); t["grant"]={"W":96,"C":8}; t["selection"]=["g","s",1]; t["program"]["definitions"]=J[1]; o["SheetSecond"]=t
json.dump(o,open(sys.argv[2],"w"))
