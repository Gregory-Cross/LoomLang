"""Emit independent source-bound miniature offer documents H1--H5."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def offer(label, nodes, root, pool, grant, *, link, decl=(), reserved=(), offered="u",
          schedule="no-external-interruption"):
    return {
        "batch":"0196-independent","start":label,
        "context":{"admission":"A0","admission_map":"M0","build":"paper",
                   "descriptors":{"canonical":"K0","hash":"H0","profile":"a3a-pair"},
                   "export":"b","program":label,"scope":"serial-root","schedule":schedule},
        "pool":pool,"admissions":{"h":offered},"offered":["h"],"grant":{"W":grant[0],"C":grant[1]},
        "declarations":list(decl),"builtin_pool":list(reserved),
        "program":{"definitions":{"d":{"parameters":["p"],"root":root,"sites":nodes}},"entry":"d"},
        "selection":["d",link,1],
    }


def make():
    h1=offer("H1-post-last-holder",{"k":["let","j","t2"],"j":["let","t1","v"],
              "t1":["tuple",["a"]],"a":["literal","u"],"v":["literal","u"],
              "t2":["tuple",["b"]],"b":["literal","u"]},"k",{"u":1},(10,4),link="t2")
    h2=offer("H2-case-distinction",{"t":["tuple",["c","d","f"]],
              "c":["case","option",0,"a"],"a":["literal","e"],
              "d":["case","option",0,"b"],"b":["literal","u"],
              "f":["case","a",0,"g"],"g":["literal","e"]},
              "t",{"u":1,"e":["tuple",[]],"z":["case","option",2,0,"e"]},
              (20,10),link="t",decl=(("a",1),),reserved=("e","z"))
    h3base={"k":["let","zlen","t"],"zlen":["length","e0"],"e0":["literal","e"],
            "t":["tuple",["u0"]],"u0":["literal","u"]}
    h3a=offer("H3a-seeded-zero",h3base,"k",{"u":1,"e":["tuple",[]],"z":0},(8,3),link="zlen")
    h3b=offer("H3b-unseeded-zero",h3base,"k",{"u":1,"e":["tuple",[]]},(8,3),link="zlen")
    base={"t":["tuple",["e0"]],"e0":["literal","e"]}
    seed={"e":["tuple",[]],"none":["case","option",2,0,"e"]}
    h4=offer("H4-hold-stop",base,"t",seed,(5,2),link="t",reserved=("e","none"),offered="e",
             schedule={"selection":["d","t",1],"after":"hold","cause":"timer"})
    h5=offer("H5-commit-stop",base,"t",seed,(5,2),link="t",reserved=("e","none"),offered="e",
             schedule={"selection":["d","t",1],"after":"commit","cause":"timer"})
    return [h1,h2,h3a,h3b,h4,h5]


def main():
    out=ROOT/"offers"
    out.mkdir(exist_ok=True)
    for d in make():
        b=(json.dumps(d,ensure_ascii=False,separators=(",",":"))+"\n").encode("utf-8")
        (out/(d["start"]+".json")).write_bytes(b)
    print("six independently written M2-offer-shaped source controls")


if __name__=="__main__":
    main()
