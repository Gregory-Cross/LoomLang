"""The proposed repairs for finds 1 and 2, on scratch copies.  python repairs.py
Before: the find. After: a refusal before entry, or the limit of a record. Then the frozen streams of E1 must stay (corpus.py)."""
import json
import lab, own
R, A = "m1_runtime.c", "m1_records.c"
SEED = (R, "    return (!input || r->input)?M1_OK:M1_INVALID;\n", """    for (size_t j=1;j<r->im->count;++j) {
        const node *p=&r->im->nodes[j];
        size_t i=0;
        if (p->op!=LITERAL) continue;
        while (i<o->pool_count && strcmp(p->literal,o->pool[i].key)) ++i;
        if (i==o->pool_count) return M1_INVALID;
    }
    return (!input || r->input)?M1_OK:M1_INVALID;
""")
REPORT = (A, "    A1_WATCH(l,r,10);\n", "#ifdef LOOM_A2\n    l->limit=A1_RECORD_BYTES; l->at_limit=\"record bytes\";\n#endif\n    A1_WATCH(l,r,10);\n")


def main():
    s = json.loads((lab.M2 / "frozen/A1/batch-A/starts/AG01.json").read_bytes())
    s["program"] = dict(entry="d0", definitions=dict(d0=dict(parameters=["p0"], root="n0", sites=dict(n0=["literal", "gone"]))))
    one = json.dumps(s).encode()
    two = own.doc("big", own.tree(own.L("z")), {"z": 1, "x" * 3900000: ["case", "a", 3, 1, "z"], "t": ["tuple", ["x" * 3900000]]}, "t")[1]
    for name, raw, edit in (("find 1", one, SEED), ("find 2", two, REPORT)):
        for label, edits in (("as it is", ()), ("repaired", (edit,))):
            got = lab.run(lab.build(raw, "gcc-asan", edits=edits)[0], lab.offer_of(raw))
            print(name, label, "exit", got[0], len(got[1]), "bytes of records", got[2].decode().strip(), lab.verdict(got) or "well")
    import corpus, sys
    sys.argv = ["corpus.py", "gcc-plain", "--part", "streams", "--jobs", "2"]
    old = lab.units_of
    def units_of(raw, mode="production", plant=None, edits=()):  # `seed` is in E1 only
        e1 = lab.a1_emit.edition_name(json.loads(raw)["context"]["descriptors"]["profile"]) == "E1"
        return old(raw, mode, plant, [REPORT, SEED] if e1 else [REPORT])
    lab.units_of = units_of
    corpus.main()


main()
