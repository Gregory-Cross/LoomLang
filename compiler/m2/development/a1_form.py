"""Tuples that a compiled program forms, against the frozen table E2-A2A. python -B a1_form.py NEW_FOLDER

Hold the shared build and run slots and the memory cap. Every control of the table that enters its program and that this emitter
takes becomes one image, and each observer's output must be the frozen stream, byte for byte, with the frozen counts, not only at
least. The images are real bundles, but their frames are not measured, so this is a test of the runtime and no purchase.
A twin is an image whose runtime has an edited text. What it must print is made here from the frozen stream and the page (S2 4.2),
not taken from a run.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine"), str(HERE.parent)]
import a1_compare
import a1_emit
import a1_offer

FROZEN = HERE.parent / "frozen/A1"
E2 = FROZEN / "addenda/E2-A2A"
ROWS = json.loads((E2 / "CONTROLS.json").read_bytes())["rows"]
SIDE = {(r["variant"], r["observer"], r["build_mode"]): r for r in json.loads((FROZEN / "addenda/MINIMA/E2-A2A.json").read_bytes())["rows"]}
TAKEN = "a2-tuple-pair"


def balanced(pool, owners, blocks):
    """The live record of a run that gave everything back."""
    return dict(pool_acquired=pool, pool_released_at_close=pool, owners_acquired=owners, owners_released=owners,
                blocks_allocated=blocks, blocks_freed=blocks, held_before_close=0, held_by_walk=0, evidence="ok")


class Row:
    def __init__(self, row):
        self.row, self.name = row, "%s, %s, %s" % (row["control"], row["build_mode"], row["observer"])
        self.start = (E2 / row["source"]["path"]).read_bytes()
        self.offer = (E2 / row["emitted_offer"]["path"]).read_bytes()
        self.stream = (E2 / row["stream"]["path"]).read_bytes()
        self.records = self.stream.splitlines(keepends=True)

    def triples(self):
        side = SIDE[self.row["variant"], self.row["observer"], self.row["build_mode"]]
        return a1_emit.whole_floors(self.row, side, self.stream)["triples"]


def pick(control, mode="development", observer="ordinary"):
    found = [r for r in ROWS if (r["control"], r["build_mode"], r["observer"]) == (control, mode, observer)]
    return Row(found[0])


def chosen():
    """Each control once, in production if the table has it, for each observer."""
    entered = [r for r in ROWS if r["profile"] == TAKEN and not r["exit"] and b'"kind":"pre-entry"' not in (E2 / r["stream"]["path"]).read_bytes()[:400]]
    has = {r["control"] for r in entered if r["build_mode"] == "production"}
    return [Row(r) for r in entered if (r["build_mode"] == "production") == (r["control"] in has)]


def stopped(row, event):
    """The frozen stream up to this event, then the stop of a guard after the hold, and a projection that shows the cause."""
    paid, before = json.loads(row.records[event]), json.loads(row.records[event - 1])
    stop = a1_compare.stop_record(paid, before["latest_debit"], "memory guard")
    end = json.loads(row.records[-1])
    end["projection"] = dict(later_readable_state={}, public_actions=[], stop=dict(cause="memory guard"))
    end["private_projection_accesses"] = []
    return b"".join(row.records[:event]) + stop + json.dumps(end, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode() + b"\n"


def forms(row):
    """The numbers of the records that form a tuple."""
    return [i for i, r in enumerate(row.records) if json.loads(r).get("event") == "tuple"]


BLOCK = ("    block *b=e->box=allocate_block(n);\n", "    static size_t left=%d; block *b=e->box=left--?allocate_block(n):NULL;\n")
ENTRY = ("    e->fresh=reserve_content(r,b,hash);\n", "    static size_t left=%d; e->fresh=left--?reserve_content(r,b,hash):NULL;\n")
FIELD = "    size_t hash=slots_hash(b);\n    const content *found"
READY = "            if (e.route==FORMING && !fields_ready(r,e.box)) goto cancel;\n"  # after the record, which checks the fields itself
HASHES = [("    size_t h=b->arity;\n", "    if (b) return 7;\n    size_t h=b->arity;\n")]
SMALL = [("    r->contents=calloc(size,sizeof *r->contents);\n    r->content_mask=size-1;\n", "    r->contents=calloc(1,sizeof *r->contents);\n    r->content_mask=0;\n")]
NAMES = "same_name(c->slot[j],b->slot[j]->id)"
LIMIT = lambda n: [("m1_records.c", "#define A1_RECORD_BYTES 4000000", "#define A1_RECORD_BYTES %d" % n)]
GUARD = "m1 child: memory guard\n"
QUOTE = "    size_t n=s->arity,sum=0;\n"
NAMED = [(QUOTE, """    for (size_t i=0;i<r->o->pool_count;++i) {
        const m1_natural_entry *q=r->o->pool+i;
        m1_nat value={0};
        if (!q->decimal) continue;
        const key *k=m1_nat_parse(&value,q->decimal)==NAT_OK?lookup(r,&value):NULL;
        m1_nat_clear(&value);
        if (!k || k->id.pool!=q->key) return fail(r,"a numeral without its name");
    }
""" + QUOTE)]


def twins():
    """name, edits, row, exit, stderr, live record or None, the output or a function of it"""
    g, ix, chain, own = pick("B4-G31"), pick("IX1"), pick("LC1-long"), []
    first, second, third = forms(g)
    pool, owners, blocks = g.triples()[-1]

    def upto(row, event, more=0):
        """Counts after a stop at this record: what the frozen floors have before it, with `more` blocks."""
        p, o, b = row.triples()[event]
        return balanced(p, o, b + more)

    for name, edit, left, event, more in (("no storage for the first tuple's block", BLOCK, 0, first, 0), ("no storage for the last block", BLOCK, 2, third, 0),
                                          ("no storage for the first key", ENTRY, 0, first, 1), ("no storage for the last key", ENTRY, 1, third, 1)):
        own.append((name, [(edit[0], edit[1] % left)], g, 3, GUARD, upto(g, event, more), stopped(g, event)))
    dead = lambda at, what: [(at, "    %s\n%s" % (what, at))]
    own += [
        ("all hashes equal", HASHES, g, 0, "", balanced(pool, owners, blocks), g.stream),
        ("one chain, and no larger table", [*SMALL, ("    content **larger=calloc(mask+1,sizeof *larger);", "    content **larger=NULL;")],
         chain, 0, "", balanced(*chain.triples()[-1]), chain.stream),
        ("the table grows from one chain", SMALL, chain, 0, "", balanced(*chain.triples()[-1]), chain.stream),
        # The outer tuple has two fields too, so without the comparison it takes the inner one's name.
        ("equal hashes, no comparison", [*HASHES, (NAMES, "(%s || true)" % NAMES)], ix, 0, "", balanced(*ix.triples()[-1]), None),
        ("a dead field", dead(READY, "if (s->op==TUPLE && r->formed) e.box->slot[1]->state=DYING;"), g, 2, None, None, b"".join(g.records[:second])),
        ("no room in a field's count", dead(FIELD, "if (r->formed) b->slot[0]->refs=SIZE_MAX;"), g, 2, "m1 child: retain overflow\n", None, b"".join(g.records[:second])),
    ]
    # No program of this edition forms a natural, so only a look from inside shows the names of the pool's numerals.
    unused = pick("B4-G08", "production")  # nothing reaches its v0
    own += [("every numeral of the pool has its name", NAMED, unused, 0, "", balanced(*unused.triples()[-1]), unused.stream),
            ("the same look, without the names", [*NAMED, ("    return name_numerals(r);\n", "    (void)name_numerals;\n    return true;\n")],
             unused, 2, "m1 child: a numeral without its name\n", None, b"".join(unused.records[:forms(unused)[0]]))]
    most = max(len(r) for r in g.records)
    at = next(i for i, r in enumerate(g.records) if len(r) == most)
    own += [("the longest record just fits", LIMIT(most), g, 0, "", balanced(pool, owners, blocks), g.stream),
            ("one byte too many", LIMIT(most - 1), g, 3, "m1 child: record bytes\n", None, b"".join(g.records[:at]))]
    assert at == second
    return own


def judge(name, program, row, code, err, live, output):
    begun, differ = time.perf_counter(), {}
    got, text, error, record = a1_offer.child(program, row.offer)
    text = text.encode("utf-8")
    if got != code:
        differ["exit"] = [code, got]
    if err is not None and error != err:
        differ["stderr"] = [err[-300:], error[-300:]]
    for k, v in (live or {}).items():
        if record.get(k) != v:
            differ[k] = [v, record.get(k)]
    if output is not None and text != output:
        at = next((i for i, (a, b) in enumerate(zip(text, output)) if a != b), min(len(text), len(output)))
        differ["output"] = [at, output[at - 60:at + 120].decode("utf-8", "replace"), text[at - 60:at + 120].decode("utf-8", "replace")]
    return dict(case=name, differ=differ, words=error[-200:], seconds=round(time.perf_counter() - begun, 2)), text


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, help="new folder for the builds and report.json, outside the repository")
    out = parser.parse_args().folder
    out.mkdir()
    began, build = time.perf_counter(), a1_offer.workshop(out)[0]
    rows, own = chosen(), twins()
    jobs = [(r.name, r, [], 0, "", balanced(*r.triples()[-1]), r.stream) for r in rows]
    jobs += [("twin " + n, r, edits, code, err, live, output) for n, edits, r, code, err, live, output in own]
    plans = {}
    for name, r, edits, *_ in jobs:
        plans.setdefault((r.row["source"]["sha256"], r.row["build_mode"], json.dumps(edits)), ("image %d" % len(plans), json.loads(r.start), r.row["build_mode"], edits))
    with ThreadPoolExecutor(3) as pool:
        made = dict(zip(plans, pool.map(lambda p: build(*p), plans.values())))
        built = round(time.perf_counter() - began, 1)
        seen = list(pool.map(lambda j: judge(j[0], made[j[1].row["source"]["sha256"], j[1].row["build_mode"], json.dumps(j[2])], j[1], *j[3:]), jobs))
    results = {r["case"]: (r, text) for r, text in seen}
    # Without the comparison the outer tuple takes the inner one's name. The page says Formed 2 and `interned` false.
    text = results["twin equal hashes, no comparison"][1].splitlines()
    outer = json.loads(text[forms(pick("IX1"))[-1]])["fragments"][-1]["publication"]
    if (outer["interned"], outer["reference"], outer["slots"]) != (True, ["formed", 1], ["v0", ["formed", 1]]):
        results["twin equal hashes, no comparison"][0]["differ"]["publication"] = [outer]
    dead = results["twin a dead field"][0]
    if not (dead["words"].startswith("m1 child: dead block") and dead["words"].endswith(", retain\n") and "in slot 1 of " in dead["words"]):
        dead["differ"]["words"] = dead["words"]
    failed = [r["case"] for r, _ in seen if r["differ"]]
    summary = dict(seconds=[built, round(time.perf_counter() - began, 1)], images=len(plans), frozen_rows=len(rows),
                   controls=len({r.row["control"] for r in rows}), twins=len(own), failed=failed)
    (out / "report.json").write_text(json.dumps(dict(summary, rows=[r for r, _ in seen]), indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    for r, _ in seen:
        if r["differ"]:
            print("BAD", json.dumps(r, ensure_ascii=False)[:900])
    print(json.dumps(summary))
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
