"""Print individually extractable offer lines preserving written member order."""
import argparse
import json
from pathlib import Path
from copy import deepcopy

from starts import collect

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("inputs",type=Path)
    args=ap.parse_args()
    excluded={e["replaces"]:e for e in json.loads(Path(__file__).with_name("ERRATUM-INDEX.json").read_bytes())}
    seen=set()
    for doc,_observer in collect(args.inputs):
        if doc["start"] in seen: continue
        seen.add(doc["start"])
        if doc["start"] in excluded:
            doc=deepcopy(doc)
            item=excluded[doc["start"]]
            old=doc["start"]
            doc["start"]=doc["context"]["program"]=item["name"]
            assert old!=doc["start"]
            b=doc["program"]["definitions"]["other"]["sites"]["out"]
            assert b==["local","f.r0.p1"]
            b[1]="other.r0.p1"
        print(json.dumps(doc,ensure_ascii=False,separators=(",",":"),allow_nan=False))
if __name__=="__main__":
    main()
