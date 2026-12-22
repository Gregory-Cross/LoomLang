"""Audit written binder placement/tree shape over frozen model offers, not full admission."""
import argparse
import collections
import json
from pathlib import Path

def audit_doc(w):
    definitions=w["program"]["definitions"]
    out=[]
    for d,f in definitions.items():
        nodes=f["sites"]
        params=f["parameters"]
        seen=collections.Counter()
        def error(site,why): out.append([d,site,why])
        def walk(s,env,active):
            if s in active: error(s,"site cycle"); return
            if s not in nodes: error(s,"site missing"); return
            seen[s]+=1
            if seen[s]>1: error(s,"non-tree shared site"); return
            if len(active)>=64: error(s,"scope checker capped"); return
            n=nodes[s]
            a=active|{s}
            op=n[0]
            if op=="local":
                if n[1] not in env:error(s,"out-of-scope "+n[1])
            elif op=="let":
                walk(n[1],env,a);walk(n[2],env|{d+"."+s},a)
            elif op=="case_of":
                walk(n[1],env,a)
                for j,(_,b) in enumerate(n[3]):
                    walk(b,env|{f"{d}.{s}.b{j}"},a)
                if n[4] is not None:walk(n[4],env,a)
            elif op=="case":walk(n[3],env,a)
            elif op=="length":walk(n[1],env,a)
            elif op=="get":
                for c in n[1:]:walk(c,env,a)
            elif op in ("tuple","prim","call"):
                cs=n[-1]
                if op=="call":
                    if n[1] not in definitions: error(s,"undeclared callee")
                    elif len(cs)!=len(definitions[n[1]]["parameters"]):error(s,"wrong call arity")
                if op=="prim" and len(cs)==2 and cs[0]==cs[1]: cs=cs[:1]
                for c in cs:walk(c,env,a)
            elif op!="literal":error(s,"unknown node "+op)
        if set(params)&set(nodes): error(d,"parameter collides with site")
        if "root" in f:walk(f["root"],{d+"."+p for p in params},set())
        else:
            def pat_vars(p,acc,depth):
                if depth>=32: error(d,"pattern depth cap");return
                if p[0]=="var":acc.append(p[1])
                elif p[0]=="con":
                    for c in p[3]:pat_vars(c,acc,depth+1)
            for j,h in enumerate(f["rules"]):
                vs=[]
                for p in h["patterns"]:pat_vars(p,vs,0)
                walk(h["body"],{f"{d}.r{j}.{v}" for v in vs},set())
        for extra in sorted(set(nodes)-set(seen)): error(extra,"disconnected written site")
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument("directory",type=Path)
    a=p.parse_args()
    result={}
    fs=sorted(a.directory.glob("*.json"))
    assert 0<len(fs)<=100
    for f in fs:
        assert f.stat().st_size<100_000
        document=json.loads(f.read_bytes())
        errors=audit_doc(document)
        if errors:result[f.name]=errors
    print(json.dumps({"scanned":len(fs),"scope_faults":result},indent=2,sort_keys=True))
if __name__=="__main__":
    main()
