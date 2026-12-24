"""compare.py PLANS TEXTS : the plans made by hand beside the emitter's C text. TEXTS/NAME-D.c is the text for D open calls."""
import json, re, sys
from pathlib import Path

def facts(texts, name, depths):
    t = (Path(texts) / f"{name}-64.c").read_text()
    raw = [re.findall(r'"[^"]*"|[^,{}]+', l) for l in t.split("static const node nodes[]={\n")[1].split("\n};")[0].split("\n")]
    defs = {}
    out = {"rows": [r[0].strip('"') for r in raw[1:]], "cells": [int(r[12]) for r in raw[1:]]}
    owner = lambda r: raw[r][8].strip('"')
    calls = {i: raw[i][9].strip('"') for i in range(1, len(raw)) if raw[i][3] == "CALL"}
    # functions as printed: every definition (with a body) in the text
    parts = re.split(r"^(?=static __attribute__.*\{$)", t, flags=re.M)[1:]
    order, body = [], {}
    for p in parts:
        n = re.match(r".*?(group_\d+|definition_\d+|root)\(", p)[1]
        order.append(n); body[n] = p
    out["order"] = order
    entry = raw[0][8].strip('"')
    number = {entry: 0}
    for n, p in body.items():
        if n.startswith("definition_"):
            step = re.search(r"a1_(?:step|open|enter|bind)\(r,&f,(\d+)\)", p)
            number[owner(int(step[1]))] = int(n[11:])
    out["definitions"] = [k for k, _ in sorted(number.items(), key=lambda x: x[1])]
    f = re.search(r"first\w*\[\]=\{([\d,]+)\}", t); out["first"] = json.loads(f"[{f[1]}]") if f else None
    out["written"] = json.loads("[" + re.search(r"written\[\]=\{([\d,]+)\}", t)[1] + "]")
    frames, jumps, handed, waiting, drivers = {}, {}, {}, {}, {}
    names = dict(re.findall(r'if\(i==(\d+)\) return "full destination ([^"]*)"', t.split("const char *a1_full(size_t i) {")[1].split("return \"full destination projection")[0]))
    frames["root"] = [names[str(i)] for i in range(len(names))]
    for cases, inside in re.findall(r"((?:case \d+:\n)+)(.*?)break;", t.split("const char *a1_cell_full")[1], flags=re.S):
        call = int(re.findall(r"\d+", cases)[0])
        frames[f"definition_{number[calls[call]]}"] = re.findall(r"full destination ([^\"]*)\"", inside)
    for n, p in body.items():
        if n.startswith("group"):
            drivers[n] = {"ways": [[int(a), int(b)] for a, b in re.findall(r"if\(call==(\d+)\) \{ if\(!definition_(\d+)", p)],
                          "room": int(re.search(r"cell pass\[(\d+)\];", p)[1])}
            continue
        assert int(re.search(r"cell frame\[(\d+)\]", p)[1]) == len(frames[n]), n
        for found, into in ((r"a1_jump\(r,&f,(\d+)", jumps), (r"a1_hand\(r,&f,(\d+)", handed)):
            if (x := sorted(map(int, re.findall(found, p)))): into[n] = x
        if (x := re.findall(r"if\(!((?:group|definition)_\d+)\(r,&f,(\d+),pass\)", p)): waiting[n] = {k: v for v, k in x}
    out.update(frames=frames, jumps=jumps, handed=handed, waiting=waiting, drivers=drivers, tables={})
    for d in depths:
        s = (Path(texts) / f"{name}-{d}.c").read_text()
        size = lambda a: int(m[1]) if (m := re.search(rf"loom_a1_{a}\[(\d+)\]=", s)) else 0
        out["tables"][d] = [size("tickets"), size("sets"), size("positions"), size("subjects")]
    # variables: of each let its cell; of arms and rules the cell of every read of them
    out["variables"] = {}
    for i in range(1, len(raw)):
        if raw[i][3] == "LET": out["variables"][str(i)] = [[int(raw[i][11])]]
    out["reads"] = {str(i): int(raw[i][11]) for i in range(1, len(raw)) if raw[i][3] == "LOCAL"}
    return out

def leaves(x, y, at=""):
    if isinstance(x, dict) and isinstance(y, dict):
        for k in sorted({*x, *y}): yield from leaves(x.get(k, "absent"), y.get(k, "absent"), f"{at}/{k}")
    elif isinstance(x, list) and isinstance(y, list) and len(x) == len(y) and x:
        for i, (a, b) in enumerate(zip(x, y)): yield from leaves(a, b, f"{at}/{i}")
    else: yield at, x, y

bad = 0
for plan in json.loads(Path(sys.argv[1]).read_text()):
    hand = dict(plan["hand"]); text = facts(sys.argv[2], plan["name"], list(hand["tables"]))
    # reads of variables, by hand: the cell that the plan gives to the name read
    where = {}
    for i, name in enumerate(hand["definitions"]):
        d = plan["program"]["definitions"][name]
        for k, p in enumerate(d["parameters"]): where[f"{name}.{p}"] = k
    row_of = {}
    owner, at = [], 0
    for i, site in enumerate(hand["rows"], 1):
        cands = [n for n in hand["definitions"] if site in plan["program"]["definitions"][n]["sites"] or site == "rules."]
        while hand["definitions"][at] not in cands: at += 1
        owner.append(hand["definitions"][at]); row_of[owner[-1], site] = i
        d = plan["program"]["definitions"][owner[-1]]
        if site == d.get("root", "rules."): at += 1
    for i, cells in hand["variables"].items():
        name, site = owner[int(i) - 1], hand["rows"][int(i) - 1]; d = plan["program"]["definitions"][name]
        if site == "rules.":
            for r, (rule, cs) in enumerate(zip(d["rules"], cells)):
                for p, c in zip([p for p in rule["patterns"] if p[0] == "var"], cs): where[f"{name}.r{r}.{p[1]}"] = c
        elif d["sites"][site][0] == "let": where[f"{name}.{site}"] = cells[0][0]
        else:
            for k, c in enumerate(cells):
                if c: where[f"{name}.{site}.b{k}"] = c[0]
    hand["reads"] = {str(i): where[plan["program"]["definitions"][owner[i - 1]]["sites"][s][1]] for i, s in enumerate(hand["rows"], 1)
                     if s != "rules." and plan["program"]["definitions"][owner[i - 1]]["sites"][s][0] == "local"}
    hand["variables"] = {i: v for i, v in hand["variables"].items() if i in text["variables"]}   # the others are compared by their reads
    every = list(leaves(hand, text)); wrong = [l for l in every if l[1] != l[2]]; bad += len(wrong)
    print(f"program {plan['name']}: {len(every)} answers, {len(wrong)} differ")
    for at_, x, y in wrong: print("  ", at_, "hand", json.dumps(x), "text", json.dumps(y))
sys.exit(bad > 0)
