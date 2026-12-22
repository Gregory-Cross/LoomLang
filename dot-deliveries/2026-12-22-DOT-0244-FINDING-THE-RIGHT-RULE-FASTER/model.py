"""0244 normal, finite, already-admitted tree dispatch; NOT Loom wire or runtime."""
import random
import json
import hashlib
import time
from collections import defaultdict

TAGS = (("A", 2, 0), ("A", 2, 1), ("B", 2, 0), ("B", 2, 1))
EMPTY = ("tuple", ())
GROUPS = (2, 4, 8, 16, 32)
SEEDS = (244000, 245000, 246000, 247000, 248000)

def value(rng, cap=4):
    if cap and rng.randrange(4) != 0:
        return ("case", rng.choice(TAGS), value(rng, cap-1))
    return rng.choice([("nat", rng.randrange(8)), EMPTY, ("tuple", (("nat", rng.randrange(8)),))])

def pattern(rng, var, cap=3, root=True):
    if cap == 0 or rng.randrange(4) == 0:
        return ("var", var)
    child = None if rng.randrange(4) == 0 else pattern(rng, var, cap-1, False)
    return ("con", rng.choice(TAGS), child)

def matching_value(rng, pat, cap=4):
    if pat[0] == "var":
        return value(rng,cap)
    return ("case", pat[1], EMPTY if pat[2] is None else matching_value(rng, pat[2],cap-1))

def canonical(item):
    return json.dumps(item, separators=(",", ":"), sort_keys=True)

def fields(v):
    # abstract header; toy counts each retrieval as one operation
    if v[0] == "case":
        return ("case", v[1])
    if v[0] == "tuple":
        return ("tuple", len(v[1]))
    return ("nat",)

def mismatch(header, tag):
    if header[0] != "case":
        return "non-case"
    if header[1][:2] != tag[:2]:
        return "other-choice"
    if header[1][2] != tag[2]:
        return "other-alternative"
    return None

def rec_seq(pat, v, pos, depth, bound, st, trace):
    if pat[0] == "var":
        bound.append((pat[1], pos, depth, v))
        return None
    st["predicates"] += 1
    st["fresh_header"] += 1
    trace.append(("header", pos, depth))
    why = mismatch(fields(v), pat[1])
    if why:
        return (pos, depth, why)
    st["fresh_slot"] += 1
    trace.append(("slot", pos, depth))
    child = v[2]
    if pat[2] is None:
        st["predicates"] += 1
        st["fresh_header"] += 1
        trace.append(("empty", pos, depth+1))
        if fields(child) != ("tuple", 0):
            return (pos, depth+1, "nonempty-payload")
        return None
    return rec_seq(pat[2], child, pos, depth+1, bound, st, trace)

def sequential(heads, args):
    failures, trace = [], []
    st = defaultdict(int)
    for i, head in enumerate(heads):
        bind = []
        st["heads"] += 1
        for j, pat in enumerate(head, 1):
            fail = rec_seq(pat, args[j-1], j, 0, bind, st, trace)
            if fail:
                failures.append((i, fail, bind))
                break
        else:
            return (i, bind, failures, trace), dict(st)
    return (None, [], failures, trace), dict(st)

def compile_templates(heads):
    plans = []
    for head in heads:
        steps = []
        for pos, pat in enumerate(head, 1):
            depth = 0
            while pat[0] == "con":
                steps.append(("header", pos, depth, pat[1]))
                steps.append(("slot", pos, depth, None))
                depth += 1
                if pat[2] is None:
                    steps.append(("empty", pos, depth, None))
                    break
                pat = pat[2]
            else:
                steps.append(("var", pos, depth, pat[1]))
        plans.append(tuple(steps))
    return tuple(plans)

def prepared(plans, args):
    # A path-addressed lazy fact table; initialized only with available arguments.
    headers, nodes = {}, {(p,0):v for p,v in enumerate(args,1)}
    st = defaultdict(int)
    trace, failures = [], []
    for i, steps in enumerate(plans):
        bind = []
        st["heads"] += 1
        for op,p,d,target in steps:
            key = (p,d)
            st["template_steps"] += 1
            if op == "var":
                st["node_table_reads"] += 1
                bind.append((target,p,d,nodes[key]))
                continue
            trace.append((op,p,d))
            st["cache_lookups"] += 1
            if op == "slot":
                target_key = (p,d+1)
                if target_key not in nodes:
                    st["fresh_slot"] += 1
                    nodes[target_key] = nodes[key][2]
                else:
                    st["cache_hits"] += 1
                continue
            st["predicates"] += 1
            if key in headers:
                st["cache_hits"] += 1
                h = headers[key]
            else:
                st["fresh_header"] += 1
                h = fields(nodes[key])
                headers[key] = h
            # Deliberately use direct comparisons independently of rec_seq.
            why = None
            if op == "empty":
                if h != ("tuple",0):
                    why = "nonempty-payload"
            elif h[0] != "case":
                why = "non-case"
            elif h[1][0] != target[0] or h[1][1] != target[1]:
                why = "other-choice"
            elif h[1][2] != target[2]:
                why = "other-alternative"
            if why:
                failures.append((i,(p,d,why),bind))
                break
        else:
            return (i,bind,failures,trace), dict(st)
    return (None,[],failures,trace), dict(st)

def denotation(pat, val, p, d=0):
    if pat[0] == "var":
        return [(pat[1],p,d,val)]
    if val[0] != "case" or pat[1] != val[1]:
        return None
    if pat[2] is None:
        return [] if val[2] == EMPTY else None
    return denotation(pat[2],val[2],p,d+1)

def all_matches(heads,args):
    out = []
    for i,head in enumerate(heads):
        pieces = [denotation(p,v,j) for j,(p,v) in enumerate(zip(head,args),1)]
        if all(piece is not None for piece in pieces):
            out.append((i,[binding for piece in pieces for binding in piece]))
    return out

def sum_into(target, dic):
    for k,v in dic.items():
        target[k] += v

def run():
    totals = []
    digest = hashlib.sha256()
    unique = set()
    model_start = time.monotonic()
    with open("ORDINARY-RECORDS.jsonl","w",encoding="utf-8") as records, open("RULESETS.jsonl","w",encoding="utf-8") as registry:
        for group, (r, seedbase) in enumerate(zip(GROUPS, SEEDS)):
            summary = defaultdict(int)
            sstats, pstats = defaultdict(int), defaultdict(int)
            for ix in range(40):
                seed = seedbase + ix
                rng = random.Random(seed)
                arity = rng.randrange(2,5)
                # deterministic rejection sampling of duplicate rule-pattern sets only,
                # before generating any values for this set
                for _ in range(1000):
                    heads = tuple(tuple(pattern(rng,"v"+str(j)) for j in range(arity)) for _ in range(r))
                    if ix % 2 == 0:
                        heads = heads[:-1] + (tuple(("var","v"+str(j)) for j in range(arity)),)
                    raw = canonical(heads)
                    if raw not in unique:
                        unique.add(raw)
                        break
                else:
                    raise AssertionError(("cannot generate distinct ruleset",seed))
                plans = compile_templates(heads)
                summary["rulesets"] += 1
                summary["template_steps"] += sum(map(len,plans))
                registry.write(canonical({"seed":seed,"rules":r,"arity":arity,"heads":heads,"template_steps":sum(map(len,plans))})+"\n")
                for j in range(100):
                    if j < 50:
                        args = tuple(value(rng) for _ in range(arity))
                    else:
                        which = rng.randrange(r)
                        args = tuple(matching_value(rng,p) for p in heads[which])
                    seq, ss = sequential(heads,args)
                    pre, ps = prepared(plans,args)
                    matches = all_matches(heads,args)
                    expected = (matches[0][0],matches[0][1]) if matches else (None,[])
                    summary["pairs"] += 1
                    if seq != pre or seq[:2] != expected:
                        bad = {"seed":seed,"pair":j,"args":args,"heads":heads,"seq":seq,"pre":pre,"denotation":expected}
                        with open("DISAGREEMENT.json","w") as f:
                            json.dump(bad,f)
                        raise AssertionError(bad)
                    summary["equal"] += 1
                    summary["matched"] += bool(matches)
                    summary["unmatched"] += not matches
                    summary["overlap"] += len(matches) > 1
                    summary["rejected_heads"] += len(seq[2])
                    summary["discarded_bindings"] += sum(len(f[2]) for f in seq[2])
                    summary["selected_bindings"] += len(seq[1])
                    summary["nonreached_heads"] += r - (seq[0]+1 if seq[0] is not None else r)
                    summary["fresh_reads_saved"] += ss.get("fresh_header",0)+ss.get("fresh_slot",0)-ps.get("fresh_header",0)-ps.get("fresh_slot",0)
                    summary["pairs_with_saving"] += ps.get("cache_hits",0)>0
                    for _,(_,_,reason),_ in seq[2]:
                        summary["failure_"+reason] += 1
                    sum_into(sstats,ss)
                    sum_into(pstats,ps)
                    row={"seed":seed,"pair":j,"args":args,"record":seq,"sequential_ops":ss,"prepared_ops":ps,"matching_heads_diagnostic":[m[0] for m in matches]}
                    line=canonical(row)
                    digest.update((line+"\n").encode())
                    if j < 12:
                        records.write(line+"\n")
            totals.append({"rules_per_set":r,"summary":dict(summary),"sequential_ops":dict(sstats),"prepared_ops":dict(pstats)})
    out = {"groups":totals,"distinct_rulesets":len(unique),"all_pair_digest":digest.hexdigest(),"wall_seconds_whole_desk_model":time.monotonic()-model_start}
    with open("COUNTS.json","w") as f:
        json.dump(out,f,indent=2)
    print(json.dumps(out, indent=2))

if __name__=="__main__":
    run()
