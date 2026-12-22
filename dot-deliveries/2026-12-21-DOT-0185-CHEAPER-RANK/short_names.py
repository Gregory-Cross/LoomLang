"""A3b case-name unchanged, alpha-renaming only for the selected H8 document."""
import copy
from fixture import names,encode

def alphadoc(doc,shorten_defs=True):
    # Reserve the semantically named stages for meter boundary observations.
    keep={"pairings", "timefuel", "matrix", "eliminate","main"}
    allf=doc["program"]["definitions"]
    aa="abcdefghijklmnopqrstuvwxyz"
    dmap={n:(n if n in keep or not shorten_defs else aa[i]) for i,n in enumerate(allf)}
    assert len(set(dmap.values()))==len(allf)
    e=copy.deepcopy(doc)
    target={}
    for old,q in e["program"]["definitions"].items():
        new=dmap[old]
        # uppercase/digits sites and a/b/c parameters are disjoint.
        chars="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        def ids(n):
            out=""
            while True:
                n,r=divmod(n,len(chars));out=chars[r]+out
                if n==0:return out
        pos={k:ids(j) for j,k in enumerate(q["sites"])}
        par={k:aa[j] for j,k in enumerate(q["parameters"])}
        assert set(pos.values()).isdisjoint(par.values())
        root=q["root"]
        slots={}
        for site,row in q["sites"].items():
            r=list(row)
            tag=r[0]
            if tag=="local":
                bits=r[1].split(".")
                assert bits[0]==old and len(bits) in (2,3)
                bits[0]=new
                if len(bits)==3:
                    bits[1]=pos[bits[1]]
                else:
                    a=bits[1]
                    bits[1]=par[a] if a in par else pos[a]
                r[1]=".".join(bits)
            elif tag=="call":
                r[1]=dmap[r[1]];r[2]=[pos[x] for x in r[2]]
            elif tag=="prim":
                r[2]=[pos[x] for x in r[2]]
            elif tag=="tuple":
                r[1]=[pos[x] for x in r[1]]
            elif tag in ("let","get"):
                r[1],r[2]=pos[r[1]],pos[r[2]]
            elif tag=="case":
                r[3]=pos[r[3]]
            elif tag=="case_of":
                r[1]=pos[r[1]]
                r[3]=[[j,pos[x]] for j,x in r[3]]
                r[4]=None if r[4] is None else pos[r[4]]
            slots[pos[site]]=r
        target[new]={"parameters":list(par.values()),"root":pos[root],"sites":slots}
        if e["selection"][0]==old:
            e["selection"][0]=new
            e["selection"][1]=pos[e["selection"][1]]
    e["program"]["definitions"]=target
    e["program"]["entry"]=dmap[e["program"]["entry"]]
    return e, dmap
