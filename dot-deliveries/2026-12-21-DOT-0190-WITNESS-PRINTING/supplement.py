"""Small source-based E3 offers; no release or native execution."""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
def offer(s, pool, sites, root="r", *, decl=(), inp="z", selection=("d","r",1), grant=(8,4), schedule="no-external-interruption", profile="a3a-pair"):
    return {
        "batch":"0190-proposed","start":s,"context":{"admission":"A0","admission_map":"A0","build":"B0",
        "descriptors":{"canonical":"K0","hash":"H0","profile":profile},"export":"b","program":"P0",
        "schedule":schedule,"scope":"serial-root"},
        "pool":pool,"admissions":{"h":inp},"offered":["h"],"grant":dict(zip(("W","C"),grant)),
        "declarations":list(decl),"program":{"entry":"d","definitions":{"d":{"parameters":["p"],"sites":sites,"root":root}}},
        "selection":list(selection),"builtin_pool":[]
    }

def main():
    z = {"z":0}
    one = {"r":["literal","v"]}
    share = {"z":0,"v":(1<<64)+1,"e":["tuple",[]],"a0":["case","a",2,0,"e"],
             "t":["tuple",["a0","a0","v"]],"a1":["case","a",2,0,"t"],"b0":["case","b",2,0,"e"]}
    stop = lambda phase: {"selection":["d","r",1],"after":phase,"cause":"synthetic"}
    rows = [
        offer("S01-nat-65", {"z":0,"v":(1<<64)+1}, one, grant=(2,0)),
        offer("S02-nat-33", {"z":0,"v":(1<<32)+1}, one, grant=(2,0)),
        offer("S03-empty-formation", z, {"r":["tuple",[]]}, grant=(2,1)),
        offer("S04-finite-repeat", share, {"r":["tuple",["l","m"]],"l":["literal","a1"],"m":["literal","b0"]}, decl=(("a",2),("b",2)), grant=(8,4)),
        offer("S05-offered-unused", {"z":0,"t":["tuple",["z","z"]]}, {"r":["literal","z"]}, inp="t", grant=(2,0)),
        offer("S06-offered-returned", {"z":0,"t":["tuple",["z","z"]]}, {"r":["local","d.p"]}, inp="t", grant=(2,0)),
        offer("S07-before-quote", z, {"r":["tuple",[]]}, grant=(2,1), schedule=stop("before-quote")),
        offer("S08-hold", z, {"r":["tuple",[]]}, grant=(2,1), schedule=stop("hold")),
        offer("S09-commit", z, {"r":["tuple",[]]}, grant=(2,1), schedule=stop("commit")),
        offer("S10-missed-visit", z, {"r":["tuple",[]]}, grant=(2,1), selection=("d","r",2)),
        offer("S11-duplicate-choice", z, {"r":["literal","z"]}, decl=(("a",1),("a",1))),
        offer("S12-cycle-refusal", {"z":0,"e":["tuple",["a0"]],"a0":["case","a",2,0,"e"]}, {"r":["local","d.p"]}, inp="a0", decl=(("a",2),)),
        offer("S13-ordered-shape", {"z":0,"v":7,"u":2}, {"r":["tuple",["l","m"]],"l":["literal","v"],"m":["literal","u"]},grant=(11,3)),
        offer("S14-distinct-written-names", {"z":0,"a":["case","é",1,0,"z"],"b":["case","é",1,0,"z"]},
              {"r":["tuple",["l","m"]],"l":["literal","a"],"m":["literal","b"]},decl=(("é",1),("é",1)),grant=(8,4)),
    ]
    directory=OUT/"proposed-offers"
    directory.mkdir(exist_ok=True)
    for row in rows:
        p=directory/(row["start"]+".json")
        p.write_bytes((json.dumps(row,ensure_ascii=False,separators=(",",":"))+"\n").encode())
    assert len(rows)==len({x["start"] for x in rows})==14
    print("14 authored E3 offer documents; transport, compiler and comparison NOT RUN")
if __name__=="__main__":
    main()
