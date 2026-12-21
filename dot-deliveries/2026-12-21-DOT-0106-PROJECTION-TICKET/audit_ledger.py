#!/usr/bin/env python3
"""Second pass on data and pinned source text, independent of the transition model."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import argparse
import json
import resource

PUBLIC = {
    "compiler/m2/OPEN-ITEM.md": (21694, "6dd02d0e167de95d2534a2247dbdbd729f95121342b3bd5f02785bde6e9fad0a"),
    "compiler/m2/machine/a1_emit.py": (23493, "1ccec24e65d4abb0526a8de397d1f929039580eca2f97acc455660460418b4c1"),
    "compiler/m2/runtime/a1_runtime.c": (28612, "1a87922274d750a49d6656aeee5b0731724739e137da8a1dee5820fbf61b94aa"),
    "compiler/m2/runtime/a1.h": (3842, "9188936dfcf58b6ccdcab6c2543d0e1029a4bcfb14ea8f5e0ac32d6fd3116fd0"),
}
ANCHORS = {
    "OPEN-ITEM.md": {132: "GROW_PROJECTION_1", 172: "no frozen order", 176: "earn no agreement"},
    "a1.h": {7: "#if A1_DEVELOPMENT", 10: "#define A1_GUARD(site,...)", 17: "activation,ordinal,visit",
             82: 'fprintf(stderr,"U7', 124: "bool a1_project(run *);"},
    "a1_runtime.c": {
        86: "if (r->im->tickets[i].box) ++n", 87: "live_walk(n)",
        90: "drop(t->box); t->box=NULL; live_backstop()",
        99: 'if (!c->box)', 100: '"ticket index"', 102: '"retired ticket"',
        103: '"ticket generation"', 107: 'c==r->result?0:f->number', 108: '"block comparison"',
        134: 'return cleanup || fail', 145: '*c=(cell){0}', 146: '.gen=t->gen+1u',
        147: 'live_release(); drop(b)', 154: 'A1_GUARD(move_empty,if (r->result->box)',
        155: '*r->result=*src; t->holder=r->result; t->activation=0',
        156: '*src=(cell){0}', 319: 'f->number=++r->activation', 337: 'e->box,dst,f->number',
        339: '++e->box->refs', 721: 'if (r.fault) status=M1_INVALID', 732: 'close_run(&r)',
    },
    "a1_emit.py": {
        257: '(mode=="production")== (plant=="OB1p")', 281: 'loom_a1_projection={0}',
        320: 'a1_move(r,&f,%d) || !a1_release(r,&f,0,false)',
        321: 'drop-result', 322: 'if(!a1_project(r))', 323: 'keep-result',
        324: 'plant!="A11"', 326: 'i-->%d', 328: 'SIZE_MAX,true', 329: 'return a1_project(r)?',
    },
}


def read_bounded(path, cap):
    with path.open("rb") as stream:
        b = stream.read(cap + 1)
    if len(b) > cap:
        raise SystemExit("CAPPED: byte bound for " + path.name)
    return b


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pinned-source", required=True, type=Path)
    parser.add_argument("--ledger", required=True, type=Path)
    opt = parser.parse_args()
    assert __debug__ and all(0 < n <= 1 << 30 for n in resource.getrlimit(resource.RLIMIT_AS))
    for rel, (bytes_, digest) in PUBLIC.items():
        raw = read_bounded(opt.pinned_source / rel, bytes_)
        if len(raw) != bytes_ or sha256(raw).hexdigest() != digest:
            raise SystemExit("STOP: pinned public input differs: " + rel)
        print(f"source {digest} {len(raw)} {rel}")
        lines = raw.decode("utf-8").splitlines()
        for n, expected in ANCHORS[Path(rel).name].items():
            assert expected in lines[n - 1], (rel, n)
        if rel.endswith(("a1_runtime.c", "a1.h")):
            definitions = [line for line in lines if "a1_project(" in line]
            assert definitions == (["bool a1_project(run *);"] if rel.endswith(".h") else [])
    print("projector: allowed C/header contain declaration only; body and any emitted output NOT RUN")

    ledger = json.loads(read_bounded(opt.ledger, 2 * (1 << 20)))
    states, traces = ledger["states"], ledger["traces"]
    assert len(traces) == 52 and len(states) <= 1024
    count = Counter()
    for trace in traces:
        start = trace["initial"]
        assert len(trace["steps"]) <= 16
        for step in trace["steps"]:
            assert step["before"] == start
            start = step["after"]
            a, b = states[step["before"]], states[step["after"]]
            op = step["operation"]
            deltas = {box: b["refs"][box] - a["refs"][box] for box in a["refs"]}
            delta = Counter({box: n for box, n in deltas.items() if n})
            if op == "release" and "effects" in step:
                x = step["effects"]
                slot = x["slot"]
                assert a["tickets"][slot]["box"] == x["block"]
                assert b["cells"][step["cell"]] is None and b["tickets"][slot]["box"] is None
                assert b["tickets"][slot]["generation"] == a["tickets"][slot]["generation"] + 1
                assert b["normal_release_calls"] == a["normal_release_calls"] + 1
                assert delta == Counter({x["block"]: -1})
                count["ticket-retirements"] += 1
            elif op == "close-backstop":
                slot = step["slot"]
                assert a["tickets"][slot]["box"] is not None and b["tickets"][slot]["box"] is None
                assert b["tickets"][slot] == (a["tickets"][slot] | {"box": None})
                assert a["cells"] == b["cells"]
                assert b["backstop_calls"] == a["backstop_calls"] + 1
                assert delta == Counter({a["tickets"][slot]["box"]: -1})
                count["backstop-drops"] += 1
            elif op == "close-pool":
                assert len(a["pool_holds"]) - len(b["pool_holds"]) == 1
                assert delta == Counter({step["effects"]["block"]: -1})
                count["pool-drops"] += 1
            else:
                assert not delta, (trace["id"], step["step"], delta)
                if op == "move" and step["returned"]:
                    slot = a["cells"][step["cell"]][1]
                    assert b["cells"]["result"] == a["cells"][step["cell"]]
                    assert b["tickets"][slot] == (a["tickets"][slot] | {"activation": 0, "holder": "result"})
                    assert b["cells"][step["cell"]] is None if trace["id"] not in ("M08", "M09") else (
                        b["cells"][step["cell"]] == a["cells"][step["cell"]]
                    )
                    if trace["development"] == 0:
                        assert not any(key.startswith("move.destination") for key, _ in step["checks"])
                    count["holder-only-transfers"] += 1
                if op == "close-walk":
                    assert step["live_walk_argument"] == sum(t["box"] is not None for t in a["tickets"])
                    count["close-walk-arguments"] += 1
            count["adjacent-state-pairs"] += 1
        assert states[start]["phase"] == "closed"
        assert not any(states[start]["refs"].values())
    print("source anchors " + str(sum(len(a) for a in ANCHORS.values())))
    print(json.dumps(dict(count), sort_keys=True))
    print("PASS (bytes and abstract ledger delta checks; not independent review or execution)")


if __name__ == "__main__":
    main()
