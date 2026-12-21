#!/usr/bin/env python3
"""Bounded source-derived arithmetic-probe desk verifier. No Loom imports or runs."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby, combinations
import json
from pathlib import Path
import re

OPS = ("add", "sub", "mul")
MODES = ("log", "full", "full+operator", "full+operands", "full+invoice", "full+position")
BUDGET = 1024
MUTANTS = ("omit_hits", "count_all_as_added", "pre_debit", "log_argument_prep", "hide_tuple", "invent_wrong_kind_natural")
LIMITS = {"labels":6156, "events":32, "numeric_token_bytes":128}

def encode(obj):
    return json.dumps(obj, ensure_ascii=True, separators=(",", ":"), sort_keys=True).encode("ascii")

def dig(obj):
    return sha256(encode(obj)).hexdigest()

def event(name, site, invoice, u0, u1):
    return name, site, invoice, u0, u1

def bal(u):
    return str(u) + "," + str(BUDGET - u)

def panel():
    for op in OPS:
        for x in range(32):
            for k in range(32):
                for rev in (0, 1):
                    a,b = (str(k),"x") if rev else ("x",str(k))
                    yield (op,x,k,rev), f"def main[x]={op}[{a},{b}]"
    for op in OPS:
        for x in (0,7):
            for rev in (0,1):
                a,b = ("x","tuple[]") if rev else ("tuple[]","x")
                yield (op,x,None,rev), f"def main[x]={op}[{a},{b}]"

# Model A: a bounded reader/evaluation machine with a content table and write observer.
class Machine:
    TOKENS = re.compile(r"[a-z]+|[0-9]+|[\[\],=]")
    def __init__(self, src, x, mutate=None):
        self.x = "N" + str(x)
        self.u = 0
        self.table = {"O":0}
        self.events = []
        self.writes = []
        self.mutate = mutate
        self.literal = []
        self.token = iter((m.group(),m.start()) for m in self.TOKENS.finditer(src))
        for word in ("def","main","[","x","]","="):
            assert self.take()[0] == word
        self.root = self.term(())
        assert next(self.token, None) is None
        self.read_table = tuple(self.table)
        self.prep_added = self.make(self.x, None, "argument", 0)
        self.initial_table = tuple(self.table)
        self.pay("entry", None, (0,0,0,1))
        self.result = self.evaluate(self.root)
        self.pay("return", self.root[1], (0,0,0,0))
        assert len(self.events) <= LIMITS["events"]

    def take(self):
        return next(self.token)

    def term(self, path):
        word,offset = self.take()
        site = (0,path,offset)
        if word.isdigit():
            assert str(int(word)) == word and len(word.encode()) <= LIMITS["numeric_token_bytes"]
            value = "N" + word
            self.literal.append(value)
            self.make(value,site,"reader",0)
            return value,site,()
        if word == "x":
            return word,site,()
        assert self.take()[0] == "["
        if word == "tuple":
            assert self.take()[0] == "]"
            return word,site,()
        assert word in OPS
        left = self.term(path+(0,))
        assert self.take()[0] == ","
        right = self.term(path+(1,))
        assert self.take()[0] == "]"
        return word,site,(left,right)

    def pay(self, name, site, invoice):
        before = self.u
        self.u += sum(invoice)
        assert self.u <= BUDGET
        self.events.append(event(name,site,invoice,before,self.u))
        return before

    def make(self, value, site, kind, pre_debit):
        old = len(self.table)
        self.table.setdefault(value,old)
        added = len(self.table)-old
        self.events.append(event("make:"+kind,site,None,self.u,self.u))
        log_kind="n" if kind in ("natural","argument") else "t"
        observe = kind in ("natural","tuple")
        if self.mutate == "omit_hits" and added == 0:
            observe = False
        if self.mutate == "hide_tuple" and kind == "tuple":
            observe = False
        if self.mutate == "log_argument_prep" and kind == "argument":
            observe = True
        if observe:
            when = pre_debit if self.mutate == "pre_debit" else self.u
            delta = 1 if self.mutate == "count_all_as_added" else added
            self.writes.append("%s:%s:%d:%s" % (log_kind,bal(when),delta,value))
        return added

    def evaluate(self, node):
        kind,site,children=node
        if kind == "x" or kind.startswith("N"):
            self.pay("variable" if kind=="x" else "literal",site,(0,0,0,1))
            return self.x if kind=="x" else kind
        if kind == "tuple":
            prev=self.pay("tuple",site,(0,1,0,0))
            self.make("T0",site,"tuple",prev)
            return "T0"
        left=self.evaluate(children[0])
        right=self.evaluate(children[1])
        self.operands=(left,right)
        self.op=kind
        self.primitive_site=site
        a,b=tuple(max(1,int(v[1:]).bit_length()) if v.startswith("N") else 1 for v in self.operands)
        fault = not (left.startswith("N") and right.startswith("N"))
        part = a+b
        hi = max(a,b)
        self.invoice = (part,0,0,1) if fault else {
            "add":(part,hi+1,0,hi),"sub":(part,a,0,hi),"mul":(part,part,0,a*b)
        }[kind]
        self.pre_primitive=self.pay("wrong-kind/"+kind if fault else kind,site,self.invoice)
        if fault:
            if self.mutate=="invent_wrong_kind_natural":
                self.make("N0",site,"natural",self.pre_primitive)
            self.result_added=0
            return "O"
        x,y=int(left[1:]),int(right[1:])
        n=x+y if kind=="add" else max(x-y,0) if kind=="sub" else x*y
        result="N"+str(n)
        self.result_added=self.make(result,site,"natural",self.pre_primitive)
        return result

    def project(self):
        return {
          "op":self.op,"operands":self.operands,"invoice":self.invoice,"site":self.primitive_site,
          "read_table":self.read_table,"prep_added":self.prep_added,"initial_table":self.initial_table,
          "final_table":tuple(self.table),"result_added":self.result_added,
          "pre_primitive":self.pre_primitive,"used":self.u,"result":self.result,
          "log":";".join(self.writes) if self.writes else "-",
          "response":"|".join(("returned",self.result,"-","-","-",bal(self.u),"1",";".join(self.writes) or "-")),
          "events":tuple(self.events)
        }

# Model B: direct arithmetic formula with explicit source-coordinate and chronology derivations.
def closed(spec):
    op,x,k,rev=spec
    source_head=(0,(),12)
    z="N%d"%x
    if k is None:
        values=(z,"T0") if rev else ("T0",z)
        widths=(len(bin(x))-2,1) if rev else (1,len(bin(x))-2)
        width_pair=tuple(i or 1 for i in widths)
        token_lens=(1,7) if rev else (7,1)
        read=("O",)
        start=("O",z)
        used=width_pair[0]+width_pair[1]+4
        wrote=2+rev
        pre=3
        invoice=(sum(width_pair),0,0,1)
        new_tree=("O",z,"T0")
        kind="wrong-kind/"+op
        result="O"
        out_added=0
        emitted="t:%d,%d:1:T0"%(wrote,1024-wrote)
    else:
        kl="N%d"%k
        values=(kl,z) if rev else (z,kl)
        ns=(k,x) if rev else (x,k)
        a,b=tuple(len(bin(n)[2:]) for n in ns)
        hi=a if a>=b else b
        if op=="add":
            invoice=(a+b,hi+1,0,hi)
            ans=sum(ns)
        elif op=="sub":
            invoice=(a+b,a,0,hi)
            ans=ns[0]-ns[1] if ns[0]>ns[1] else 0
        else:
            invoice=(a+b,a+b,0,sum(a for _ in range(b)))
            ans=sum(ns[0] for _ in range(ns[1]))
        read=("O",kl)
        start=read if x==k else ("O",kl,z)
        used=3+sum(invoice)
        pre=3
        result="N%d"%ans
        out_added=int(ans!=x and ans!=k)
        new_tree=start+(result,)*out_added
        emitted="n:%d,%d:%d:%s"%(used,1024-used,out_added,result)
        token_lens=(len(str(k)),1) if rev else (1,len(str(k)))
        kind=op

    sites=((0,(0,),16),(0,(1,),17+token_lens[0]))
    chronology=[]
    if k is not None:
        chronology.append(("make:reader",sites[0 if rev else 1],None,0,0))
    chronology.extend([("make:argument",None,None,0,0),("entry",None,(0,0,0,1),0,1)])
    for i in (0,1):
        typ = ("tuple" if i==rev else "variable") if k is None else ("literal" if i==1-rev else "variable")
        structure=(0,1,0,0) if typ=="tuple" else (0,0,0,1)
        chronology.append((typ,sites[i],structure,1+i,2+i))
        if typ=="tuple":
            chronology.append(("make:tuple",sites[i],None,2+i,2+i))
    chronology.append((kind,source_head,invoice,pre,used))
    if k is not None:
        chronology.append(("make:natural",source_head,None,used,used))
    chronology.append(("return",source_head,(0,0,0,0),used,used))
    return {
      "op":op,"operands":values,"invoice":invoice,"site":source_head,
      "read_table":read,"prep_added":len(start)-len(read),"initial_table":start,
      "final_table":new_tree,"result_added":out_added,"pre_primitive":pre,"used":used,"result":result,
      "log":emitted,"response":"returned|%s|-|-|-|%d,%d|1|%s"%(result,used,1024-used,emitted),
      "events":tuple(chronology)
    }

def identity(row):
    return row["op"],row["operands"]

def keys(row):
    full = row["response"]
    return row["log"],full,(full,row["op"]),(full,row["operands"]),(full,row["invoice"]),(full,row["site"])

def grouped(rows, n, mode):
    # Partition twice: sorted projection runs versus insertion-order key map.
    a=sorted((keys(rows[i])[mode],i) for i in range(n))
    runs=sorted(tuple(y[1] for y in g) for _,g in groupby(a,key=lambda y:y[0]))
    table={}
    for i in range(n):
        key=keys(rows[i])[mode]
        table.setdefault(key,[]).append(i)
    assert runs==sorted(tuple(v) for v in table.values())
    return runs

def meta(rows, parts):
    classes=[]
    histogram=Counter()
    ambiguity=None
    for members in parts:
        seen={identity(rows[i]) for i in members}
        i=members[0]
        distinct=next((j for j in members if identity(rows[j])!=identity(rows[i])),None)
        classes.append([len(members),len(seen),i,distinct])
        histogram[(len(members),len(seen))]+=1
        if distinct is not None and ambiguity is None:
            ambiguity=[i,distinct]
    return {
      "classes":len(parts),
      "genuinely_ambiguous_classes":sum(x[1]>1 for x in classes),
      "singleton_identity_classes":sum(x[1]==1 for x in classes),
      "rows_in_ambiguous_classes":sum(x[0] for x in classes if x[1]>1),
      "computed_identities_in_ambiguous_classes":sum(x[1] for x in classes if x[1]>1),
      "largest_class":max(x[0] for x in classes),
      "first_ambiguous_pair":ambiguity,
      "histogram":[[n,k,v] for (n,k),v in sorted(histogram.items())],
      "member_partition_sha256":dig(parts),
      "class_rows":classes
    }

def find_pair(rows, projection, constraint):
    groups=defaultdict(dict)
    for i,r in enumerate(rows[:6144]):
        groups[projection(r)].setdefault(identity(r),i)
    def key(i):
        r=rows[i]
        return OPS.index(r["op"]),*(int(n[1:]) for n in r["operands"]),i
    incumbent=None
    for c in groups.values():
        for i,j in combinations(c.values(),2):
            if not constraint(rows[i],rows[j]):continue
            k,l=sorted([key(i),key(j)])
            terms=k[1:3]+l[1:3]
            candidate=(max(terms),sum(terms),k,l)
            if incumbent is None or candidate < incumbent: incumbent=candidate
    return [incumbent[2][-1],incumbent[3][-1]] if incumbent else None

def model():
    samples=list(panel())
    assert len(samples)==LIMITS["labels"] and len(set(s for s,_ in samples))==LIMITS["labels"]
    rows=[]
    changed={u:[0,None] for u in MUTANTS}
    h=sha256()
    by_panel=[sha256(),sha256()]
    for i,(s,src) in enumerate(samples):
        a=Machine(src,s[1]).project()
        b=closed(s)
        assert a==b,(i,s,src,a,b)
        rows.append(a)
        ln=encode([i,s,src,a])+b"\n"
        h.update(ln)
        by_panel[int(s[2] is None)].update(ln)
        for mod in MUTANTS:
            alt=Machine(src,s[1],mod).project()
            if alt["response"]!=a["response"]:
                changed[mod][0]+=1
                if changed[mod][1] is None:
                    changed[mod][1]=[i,a["response"],alt["response"]]
    assert all(x[0] for x in changed.values())
    pstats={}
    pairing={}
    for label,n in [("all",6156),("natural",6144)]:
        parts=[grouped(rows,n,m) for m in range(len(MODES))]
        if label=="natural":
            assert parts[0]==parts[1]
        else:
            assert parts[0]!=parts[1]
        pstats[label]={m:meta(rows,p) for m,p in zip(MODES,parts)}
        pairing[label]={m:pstats[label][m]["first_ambiguous_pair"] for m in MODES}
    def idx(op,a,b):
        return OPS.index(op)*2048+2*(32*a+b)
    pairs={
      "specified_add":[idx("add",2,5),idx("add",3,4)],
      "same_operator_different_invoice_same_full":[idx("sub",1,4),idx("sub",2,2)],
      "min_cross_operator_same_full":find_pair(rows,lambda r:r["response"],lambda a,b:a["op"]!=b["op"]),
      "min_different_invoice_same_full":find_pair(rows,lambda r:r["response"],lambda a,b:a["invoice"]!=b["invoice"]),
      "min_different_invoice_same_balance":find_pair(rows,lambda r:r["used"],lambda a,b:a["invoice"]!=b["invoice"]),
      "alias_add_2_5":[idx("add",2,5),idx("add",5,2)+1],
      "same_log_not_full_wrong_kind":[6144,6146],
    }
    for p in pairing["all"].values():
        assert p is not None
    wset={i for p in list(pairs.values())+list(pairing["all"].values()) if p for i in p}
    wset.update(range(6144,6156))
    wset.update(k[1][0] for k in changed.values())
    return {
      "schema":"loom-author-primitive-write-v1",
      "pin":"0f6015e48b41d4b4fd397a8b2576f6c147934bb1",
      "limits":LIMITS,
      "row_rule":"zero-based index; ops add/sub/mul; x then K ascending in 0..31, direct then reverse; appended controls by op, x=0 then 7, tuple-left then tuple-right",
      "ordered_row_digest_spec":"SHA-256 of ordered ASCII compact JSON lines [index,[op,x,K-or-null,reversed-or-tuple-right-flag],source,projection] with sorted object keys and one LF; natural/control digests restart SHA-256",
      "class_row_schema":"[labelled count,distinct ordered computations,least row index,least row index distinct from the representative computation or null], ordered by least row index; hash is SHA-256 of compact JSON array of all member-index lists, each list ascending and lists ordered by first index",
      "distinct_computation":"primitive tag and ordered mathematical operands including tuple kind, not label or binding/constant origin",
      "position_projection":"primitive-definition index 0, root expression path [], start byte 12; not operand spans or source identity",
      "minimization":"natural labels only; keep earliest representative of each ordered identity inside each projection; minimize (largest of four operands, sum of four operands, two lexicographic [op-rank add/sub/mul,left,right,row] keys)",
      "row_sha256":{"all":h.hexdigest(),"natural":by_panel[0].hexdigest(),"controls":by_panel[1].hexdigest()},
      "counts":{
         "labels":len(rows),"natural":6144,"controls":12,
         "mathematical_computations":len({identity(r) for r in rows}),
         "hits":sum(r["result_added"]==0 for r in rows[:6144]),
         "natural_insertions":sum(r["result_added"] for r in rows[:6144]),
         "output_log_entries":sum(r["log"].count(";")+1 for r in rows),
         "unlogged_argument_hits":sum(r["prep_added"]==0 for r in rows),
         "max_use":max(r["used"] for r in rows),
         "max_events":max(len(r["events"]) for r in rows),
         "max_numeric_token_bytes":max(len(x) for (s,src),r in zip(samples,rows) for y in (src,r["response"]) for x in re.findall(r"[0-9]+",y)),
         "controls":{"tuple_inserts":12,"wrong_kind_observations":0,"selected_primitive_returned_O":12},
      },
      "partitions":pstats,
      "pairs":pairs,
      "witnesses":[[i,*samples[i],rows[i]] for i in sorted(wset)],
      "mutations":changed
    }

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--emit",type=Path)
    p.add_argument("--check",type=Path)
    ns=p.parse_args()
    out=model()
    assert out["counts"]["max_numeric_token_bytes"]<=LIMITS["numeric_token_bytes"]
    payload=encode(out)+b"\n"
    if ns.emit:
        ns.emit.write_bytes(payload)
    if ns.check:
        assert ns.check.read_bytes()==payload
    print("PASS: two complete row derivations, both partition algorithms, all six mutants")
    print(json.dumps({"counts":out["counts"],"row_sha256":out["row_sha256"],"bytes":len(payload),
                      "partitions":{p:{k:[v["classes"],v["genuinely_ambiguous_classes"],v["largest_class"]] for k,v in ms.items()} for p,ms in out["partitions"].items()},
                      "pairs":out["pairs"],"changed":out["mutations"]},sort_keys=True))

if __name__=="__main__":
    main()
