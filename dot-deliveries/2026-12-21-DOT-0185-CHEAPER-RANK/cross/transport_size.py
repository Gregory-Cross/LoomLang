"""Label-bijection size diagnostic for bounded resolved Loom documents.

Not an installed-image probe. Different written names need an explicit
correspondence for named visits and run evidence; whitespace alone doesn't
produce these smaller sizes. JSON structure must round-trip byte-for-byte
in the no-whitespace spelling including written array/member order.
"""
import json
import string
import sys
from pathlib import Path
from replay_cards import parse, print_json
from group_replay import group


def small(i):
    alphabet = string.digits + string.ascii_lowercase
    if i < len(alphabet):
        return alphabet[i]
    return small(i // len(alphabet) - 1) + alphabet[i % len(alphabet)]


def labels(doc):
    defs = doc["program"]["definitions"]
    defmap = {old:small(i) for i,old in enumerate(defs)}
    smap = {d:{s:small(i) for i,s in enumerate(body["sites"])} for d,body in defs.items()}
    pmap = {d:{s:string.ascii_uppercase[i] for i,s in enumerate(body["parameters"])} for d,body in defs.items()}
    cm = {old:small(i) for i,old in enumerate(doc["declarations"])}
    pm = {old:small(i) for i,old in enumerate(doc["pool"])}
    return defmap,smap,pmap,cm,pm


def remapped(doc, maps):
    df, sf, pf, cf, pool = maps
    def transform(name, body):
        def s(x):
            return sf[name][x]
        def node(x):
            k,*args = x
            if k=="local":
                bits=args[0].split(".")
                assert bits[0]==name
                if len(bits)==2:
                    end=pf[name][bits[1]] if bits[1] in pf[name] else s(bits[1])
                    return [k,df[name]+"."+end]
                assert len(bits)==3
                return [k,df[name]+"."+s(bits[1])+"."+bits[2]]
            if k=="literal":
                return [k,pool[args[0]]]
            if k=="call":
                return [k,df[args[0]],[s(e) for e in args[1]]]
            if k in ("let","get"):
                return [k,s(args[0]),s(args[1])]
            if k=="length":
                return [k,s(args[0])]
            if k=="case":
                return [k,cf.get(args[0],args[0]),args[1],s(args[2])]
            if k=="tuple":
                return [k,[s(e) for e in args[0]]]
            if k=="prim":
                return [k,args[0],[s(e) for e in args[1]]]
            assert k=="case_of"
            return [k,s(args[0]),cf.get(args[1],args[1]),[[j,s(e)] for j,e in args[2]],
                    None if args[3] is None else s(args[3])]
        return {k:([pf[name][x] for x in v] if k=="parameters" else (s(v) if k=="root" else
                          {s(site):node(n) for site,n in v.items()}))
                    for k,v in body.items()}
    def program_part(p):
        return {k:(df[v] if k=="entry" else {df[d]:transform(d,b) for d,b in v.items()})
                for k,v in p.items()}
    f, o, v = doc["selection"]
    return dict(doc, pool={pool[k]:n for k,n in doc["pool"].items()},
                admissions={k:pool[v] for k,v in doc["admissions"].items()},
                declarations={cf[k]:v for k,v in doc["declarations"].items()},
                program=program_part(doc["program"]), selection=[df[f],sf[f][o],v])


def inverse(maps):
    df,sf,pf,cf,pl=maps
    rev=lambda d:{v:k for k,v in d.items()}
    return rev(df),{df[k]:rev(v) for k,v in sf.items()},{df[k]:rev(v) for k,v in pf.items()},rev(cf),rev(pl)


def blob(doc):
    return json.dumps(doc,ensure_ascii=False,separators=(",",":")).encode("utf-8")


def main():
    root=Path(sys.argv[1])
    for t in (4,6,8):
        _,base=parse(root/f"H{t}.json")
        ks = [0] if t != 8 else [0,2,4,8,16,32]
        for k in ks:
            doc = json.loads(json.dumps(base))
            if k:
                doc["program"]["definitions"]["xorrows"]=group(k)
            names=labels(doc)
            renamed=remapped(doc,names)
            assert blob(remapped(renamed,inverse(names)))==blob(doc)
            print(print_json({"t":t,"group":k,"whitespace_only":len(blob(doc)),
                              "alpha_transport":len(blob(renamed)),"round_trip":True}))


if __name__=="__main__":
    main()
