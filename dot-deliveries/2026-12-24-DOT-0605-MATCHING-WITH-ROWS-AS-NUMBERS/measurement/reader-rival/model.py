#!/usr/bin/env python3
"""Independent exact logical tariff model of only our own generated E3 fragment."""
import json,sys
from collections import Counter
from copy import deepcopy
from pathlib import Path
from generate import start,P
NONE=("option",0,())
def nat(x):return type(x) is int
def tup(x):return isinstance(x,tuple) and (not x or not isinstance(x[0],str))
def case(x):return isinstance(x,tuple) and len(x)==3 and isinstance(x[0],str)
def h(x):return max(1,x.bit_length()) if nat(x) else 1
def eval_start(d):
    defs=d["program"]["definitions"]; count=Counter(); total=[0,0]
    def pay(kind,w,c=0):
        total[0]+=w;total[1]+=c;count[kind]+=1
    def decode(ref):
        x=d["pool"][ref]
        if nat(x):return x
        if x[0]=="tuple":return tuple(decode(z) for z in x[1])
        if x[0]=="case":return x[1],x[3],decode(x[4])
        raise ValueError(x[0])
    def match(p,v,env,f,i):
        if p[0]=="var":env[f+".r"+str(i)+"."+p[1]]=v;return True
        if not case(v) or v[:2]!=(p[1],p[2]):return False
        return match(p[3][0],v[2],env,f,i) if p[3] else v[2]==()
    def run(f,args):
        o=defs[f]; env={}
        if "rules" in o:
            for i,r in enumerate(o["rules"]):
                env={}
                if all(match(p,v,env,f,i) for p,v in zip(r["patterns"],args)):
                    return ev(f,r["body"],env)
            raise ValueError("unmatched")
        env=dict(zip([f+"."+x for x in o["parameters"]],args))
        return ev(f,o["root"],env)
    def ev(f,s,env):
        x=defs[f]["sites"][s]; op=x[0]
        def E(a):return ev(f,a,env)
        if op=="local":pay(op,1);return env[x[1]]
        if op=="literal":pay(op,1);return decode(x[1])
        if op=="let":return ev(f,x[2],env|{f+"."+s:E(x[1])})
        if op=="case_of":
            v=E(x[1])
            if not case(v) or v[0]!=x[2]:return NONE
            for i,(j,b) in enumerate(x[3]):
                if j==v[1]:return ev(f,b,env|{f+"."+s+".b"+str(i):v[2]})
            return E(x[4]) if x[4] is not None else NONE
        if op=="call":
            args=[E(a) for a in x[2]];pay(op,1);return run(x[1],args)
        if op=="length":
            v=E(x[1]);w=len(v) if tup(v) else None
            if w is None:pay("length.wrong",h(v)+1);return NONE
            pay("length",1+h(w),h(w));return w
        if op=="get":
            a,b=E(x[1]),E(x[2])
            if tup(a) and nat(b) and b<len(a):pay("get.in",2+h(b));return a[b]
            pay("get.other",h(a)+h(b)+1);return NONE
        if op=="prim":
            a,b=[E(z) for z in x[2]];op=x[1];A,B=h(a),h(b);m=max(A,B);p=h(2*(A+B+2))
            if not (nat(a) and nat(b)):pay(op+".wrong",A+B+1);return NONE
            if op=="compare":
                pay(op,A+B+4+4*p+(2*m if A==B else 0),2)
                return "order",0 if a<b else 1 if a==b else 2,()
            if op=="add":
                ans=a+b;pay(op,A+B+(m+1)+4*p+2*(m+1),h(ans));return ans
            if op=="sub":
                ans=max(0,a-b);pay(op,A+B+A+4*p+2*(m+1),h(ans));return ans
        raise ValueError(x)
    pay("entry",1);result=run(d["program"]["entry"],[decode(d["admissions"][d["offered"][0]])])
    return result,total,dict(count)
def report(name,d,expected):
    r,w,c=eval_start(d);assert r==expected,(name,r,expected)
    return dict(case=name,result=r,paid=w,events=c)
if __name__=="__main__":
    sys.setrecursionlimit(100000)
    rows=[[0,1],[1,2],[2]];full={0:0,1:1,2:2}
    out=[]
    for name,d,expect in [
      ("valid",start(rows,3,full,{0,1,2},set()),1),
      ("duplicate-right",start(rows,3,{0:1,1:1,2:2},{0,1,2},set()),0),
      ("uncovered-edge",start(rows,3,full,{0,1},set()),0),
      ("oversize-cover",start(rows,3,full,{0,1,2},{2}),0),
      ("out-of-range-edge",start([[0,3],[1],[2]],3,full,{0,1,2},set()),0),
      ("too-small-matching",start(rows,3,{0:0,1:1},{0,1,2},set()),0),
      ("empty",start([],0,{},set(),set()),1),
      ("isolated",start([[]],2,{},set(),set()),1),
      ("duplicates-as-set",start([[0,0]],1,{0:0},{0},set()),1),
      ("dense7",start([list(range(7)) for _ in range(7)],7,{i:i for i in range(7)},set(range(7)),set()),1),
      ("dense7-right",start([list(range(7)) for _ in range(7)],7,{i:i for i in range(7)},set(),set(range(7))),1),
      ("sparse7",start([[i] for i in range(7)],7,{i:i for i in range(7)},set(range(7)),set()),1),
    ]:out.append(report(name,d,expect))
    (P/"model-summary.json").write_text(json.dumps(out,indent=2)+"\n")
    for r in out:print(r["case"],r["result"],r["paid"],sum(r["events"].values()))
