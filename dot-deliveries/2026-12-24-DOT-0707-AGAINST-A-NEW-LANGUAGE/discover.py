"""Finite exact enumeration of one missing bilinear square; no solver service."""
import hashlib
import itertools as it
import json
from pathlib import Path
import sqlite3
import sys
import time

def elapsed(t):
    return round(time.perf_counter() - t, 9)

def search(db):
    training = list(it.product(range(-1, 2), repeat=4))
    candidates = [
        c for c in it.product(range(-1, 2), repeat=4)
        if next((v for v in c if v != 0), 1) == 1
    ]
    db.execute("create table scores(a,b,c,d,matches,first_difference)")
    t = time.perf_counter()
    for co in candidates:
        matches, first = 0, None
        for x, y, u, v in training:
            terms = (x*u, x*v, y*u, y*v)
            q = sum(a*b for a,b in zip(co,terms))
            if (x*x+y*y)*(u*u+v*v) == (x*u+y*v)**2+q*q:
                matches += 1
            elif first is None:
                first = [x,y,u,v]
        db.execute("insert into scores values(?,?,?,?,?,?)",
                   (*co,matches,json.dumps(first)))
    db.commit()
    return len(training),len(candidates),elapsed(t)

def held_out(co):
    t = time.perf_counter()
    n = 0
    for x,y,u,v in it.product(range(-2,3), repeat=4):
        if max(abs(x),abs(y),abs(u),abs(v)) <= 1:
            continue
        a,b,c,d = co
        # Direct expansion of the candidate, rather than predictor's zip.
        assert (x*x+y*y)*(u*u+v*v)-(x*u+y*v)**2 == (
            a*x*u+b*x*v+c*y*u+d*y*v)**2
        n += 1
    return n, elapsed(t)

def cas(co):
    t = time.perf_counter()
    import sympy as sp
    x,y,u,v = sp.symbols("x y u v", integer=True)
    a,b,c,d = co
    q = a*x*u+b*x*v+c*y*u+d*y*v
    target = (x*x+y*y)*(u*u+v*v)-(x*u+y*v)**2
    factored = sp.factor(target)
    difference = sp.Poly(sp.expand(target-q*q), x,y,u,v)
    assert difference.is_zero
    return {"version":sp.__version__, "factor":str(factored),
            "zero_polynomial":difference.is_zero,"seconds":elapsed(t)}

def main():
    root = Path(sys.argv[1])
    dbpath = root/"scores.sqlite"
    assert not dbpath.exists()
    db = sqlite3.connect(dbpath)
    n,c,t = search(db)
    rows = db.execute("select * from scores order by a,b,c,d").fetchall()
    winners = [list(r[:4]) for r in rows if r[4]==n]
    assert winners == [[0,1,-1,0]]
    m,ht = held_out(winners[0])
    cas_result = cas(winners[0])
    db.close()
    data = {"training":n,"candidates":c,"evaluations":n*c,
            "winners":winners,"held_out":m,"search_seconds":t,
            "heldout_seconds":ht,"cas":cas_result,"scores":rows}
    raw = json.dumps(data,sort_keys=True,indent=2)+"\n"
    (root/"RESULTS.json").write_text(raw)
    print("result sha256",hashlib.sha256(raw.encode()).hexdigest())
    print("training",n,"candidate codes",c,"winner",winners,"held out",m)
    print("search_s",t,"holdout_s",ht,"CAS",cas_result)

if __name__ == "__main__":
    main()
