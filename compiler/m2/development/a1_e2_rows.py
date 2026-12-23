"""The comparer on rows of the frozen E2 table. No build and no image. python -B a1_e2_rows.py NEW_DIR

The receipts come from the real launcher. Its child is the stand-in of a1_sparse.py, which prints what a case tells it to, so
these cases show what the comparer accepts and what it refuses, and nothing about an image. The tables below are written by
hand from the reference's texts and SPEC-P2 R3. Exit 0 if every case gives its expected verdict.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import a1_sparse as S

NEW, E2 = S.NEW, S.FROZEN / "addenda" / "E2-A2A"
ROWS = json.loads((E2 / "CONTROLS.json").read_bytes())["rows"]
PLACE = "matching refusal, without its place"
MISMATCH = "established mismatch"
# The reference refuses these, and the image must say this.
DECODER = "invalid M1-offer-1 envelope"
WORDS = {
    DECODER: "bad-nonempty-declarations bad-declarations-list bad-reading bad-builtin_pool bad-statement bad-fixture_key "
             "bad-admission_mode bad-rule_mode bad-guard_mode bad-result_maps bad-malformed-numeral bad-unused-case-entry "
             "bad-malformed-selection TI07 gate-b4 gate-b8",
    "catalogue: a label occurs twice": "bad-repeated-key",
    "catalogue: a slot names no entry": "bad-missing-unused-edge bad-bad-edge-and-absent-handle width-path",
    "catalogue: an entry contains itself": "bad-self-cycle bad-two-node-cycle",
    "catalogue: two entries hold one value": "bad-equal-naturals bad-equal-tuples",
    "catalogue: a handle names no entry": "bad-unknown-mapped-target",
    "the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined":
        "gate-truth-unmapped gate-handle-C grounds-3 grounds-6",
}
# These stop the emitter, so they have no offer either.
STOPPED = {"bad-dangling-literal": "Subject reference ", "bad-empty-call": "Read zero call arity",
           "bad-wrong-call-arity": "Name call arity", "grounds-5": "Read form"}


class Bench(S.Bench):
    folder, known, side = E2, ROWS, "E2-A2A.json"  # a1_e3_rows.py has its own

    def __init__(self, root, control, mode="production"):
        self.root, self.table, self.plant, self.more, self.mode, self.stderr = root, self.folder, None, {}, mode, b""
        self.rows, self.floors = self.folder / "CONTROLS.json", S.FLOORS / self.side
        root.mkdir(parents=True)
        self.script = root / "child.py"
        self.script.write_text(S.CHILD, encoding="utf-8")
        at, = [i for i, r in enumerate(self.known) if (r["control"], r["observer"], r["build_mode"]) == (control, "ordinary", mode)]
        self.row = self.known[at]
        self.source_path, self.reference_path = (self.folder / self.row[k]["path"] for k in ("source", "stream"))
        self.source, self.reference = self.source_path.read_bytes(), self.reference_path.read_bytes()
        side = S.a1_emit.whole_floors(self.row, json.loads(self.floors.read_bytes())["rows"][at], self.reference)
        self.whole = S.a1_emit.completed(self.row, self.reference, side["triples"])
        frames = dict.fromkeys(S.a1_bundle.generated(self.source), 160)
        kept = []
        self.units, meta = S.a1_bundle.finish(self.source, mode, None, frames, 160 if mode == "development" else 0, kept.append)
        self.record = root / "export.p2" if kept else None
        for record in kept:
            self.record.write_bytes(record)
        self.manifest = S.a1_bundle.encode(meta)
        self.meta = json.loads(self.manifest)
        subject = S.a1_bundle.prepare(self.source, "ordinary")[0]
        for name, data in (("manifest.json", self.manifest), ("subject.json", subject), ("program.exe", b"stand-in image"),
                           ("build.json", b"{}\n"), ("module.dll", b"stand-in module")):
            (root / name).write_bytes(data)
        a = self.whole["account"]
        status = {"pre-entry refusal": "report", "refusal": "invalid"}.get(self.whole["terminal_class"], "done")
        self.decoded = dict({k: v for k, v in {**a, **a["raw_S2"]}.items() if k in NEW.COUNTERS}, edition="M2-live-2", evidence="ok",
                            phase="decoded", observer="ordinary", subject=S.sha(subject), status=status,
                            records_published=self.reference.count(b"\n"), stdout_bytes=len(self.reference), stdout_transport="ok")
        self.zero = dict(dict.fromkeys(NEW.COUNTERS, 0), edition="M2-live-2", evidence="ok", phase="before-decode", observer=None,
                         subject=None, status="invalid", records_published=0, stdout_transport="ok")

    def plan(self):
        """The plan binds the build's own record, or the gate withholds the run."""
        plan = super().plan()
        if self.record:
            plan["g2"]["export"] = self.item(self.record)
        return plan

    def more_blocks(self, pool=0, blocks=0):
        """The live record of a run that made more than the row says, and gave it all back."""
        change = dict(pool_acquired=pool, pool_released_at_close=pool, final_acquired=pool, final_released=pool,
                      blocks_allocated=blocks, blocks_freed=blocks)
        return dict(self.decoded, **{k: self.decoded[k] + n for k, n in change.items()})

    def refusal(self, text, **change):
        zero = self.zero if text == DECODER else self.decoded
        return self.child(**dict(dict(exit=2, stdout="", stderr=("m1 child: " + text + "\r\n").encode().hex(), live=zero), **change))


def verdicts(root):
    rows, benches = [], {}

    def ask(name, control, child, *want, mode="production"):
        """want: conclusion, comparison, cleanup, row_pass, reason. Or the text of the refusal to judge at all."""
        key = control, mode
        if key not in benches:
            benches[key] = Bench(root / ("%s-%s" % key), control, mode)
        b = benches[key]
        receipt = b.launch(S.re.sub(r"\W+", "-", name), child(b), lambda s: None)
        got = b.judge(NEW.compare, receipt)
        seen = [got["raised"]] if "raised" in got else [got.get(k) for k in ("conclusion", "comparison", "cleanup", "row_pass", "reason")]
        rows.append(dict(case=name, control=control, expected=list(want), observed=seen, result="pass" if seen == list(want) else "FAIL"))

    for control, comparison, conclusion in (("gate-base", "exact agreement", "agreement"), ("TI01", "exact agreement", "agreement"),
                                            ("B4-G03", "fuel claim only, incomplete", "incomplete"),
                                            ("B4-G02", "fuel claim only, incomplete", "incomplete"),
                                            ("gate-handle", "exact pre-entry report", "agreement")):
        for mode in ("production", "development"):
            ask("as frozen, " + mode, control, lambda b: b.child(), conclusion, comparison, "PASS", True, None, mode=mode)
        ask("one block too many", control, lambda b: b.child(live=b.more_blocks(blocks=1)), conclusion, comparison, "PASS", False, None)
        ask("one holder too many", control, lambda b: b.child(live=b.more_blocks(pool=1)), conclusion, comparison, "PASS", False, None)
        ask("another end", control, lambda b: b.child(live=dict(b.decoded, status="invalid")), MISMATCH, MISMATCH, "PASS", False,
            "live terminal status")
    ask("a wrong record", "TI01", lambda b: b.child(stdout=b.reference[:-1].replace("⟨2,5⟩".encode(), "⟨5,2⟩".encode()).hex() + "0a"),
        MISMATCH, MISMATCH, "PASS", False, "unexpected stream")
    ask("a block too few", "TI01", lambda b: b.child(live=b.more_blocks(blocks=-1)), "agreement", "exact agreement", "FAIL", False, None)
    ask("no storage for the pool", "TI01", lambda b: b.child(exit=3, stdout="", stderr=b"m1 child: memory guard\r\n".hex(), live=dict(
        b.more_blocks(pool=-b.decoded["pool_acquired"], blocks=-b.decoded["blocks_allocated"]), owners_acquired=0, owners_released=0,
        final_acquired=0, final_released=0, status="incomplete", records_published=0, stdout_bytes=0)),
        "incomplete", "incomplete", "PASS", False, "unplanted resource stop")
    # The printer stops at a limit of its own: no projection, and no word on whether the program is right. An earlier difference stays.
    unprinted = lambda b, out: b.child(exit=3, stdout=out.hex(), stderr=b"m1 child: projection bytes\r\n".hex(), live=dict(
        b.decoded, status="incomplete", records_published=out.count(b"\n"), stdout_bytes=len(out)))
    before = lambda b: b.reference[:b.reference[:-1].rindex(b"\n") + 1]
    ask("a limit of the printer", "TI01", lambda b: unprinted(b, before(b)), "incomplete", "incomplete", "PASS", False, "unplanted resource stop")
    ask("a wrong record, then a limit of the printer", "TI01", lambda b: unprinted(b, before(b).replace(b'"commit_ordinal":1', b'"commit_ordinal":2', 1)),
        MISMATCH, MISMATCH, "PASS", False, "published records")
    ask("a projection and a limit of the printer", "TI01", lambda b: unprinted(b, b.reference), "incomplete", "incomplete", "PASS", False, "unplanted resource stop")

    for control, text in (("bad-self-cycle", "catalogue: an entry contains itself"), ("bad-malformed-selection", DECODER),
                          ("width-path", "catalogue: a slot names no entry"), ("gate-handle-C", next(t for t in WORDS if "2 pre-" in t))):
        mode = "development" if control == "width-path" else "production"
        ask("the right words", control, lambda b: b.refusal(text), "agreement", PLACE, "PASS", True, None, mode=mode)
        ask("the words for another subject", control, lambda b: b.refusal("image or offer", live=b.decoded), MISMATCH, MISMATCH, "PASS", False,
            "refusal text", mode=mode)
    cycle = "catalogue: an entry contains itself"
    ask("the words for another fault", "bad-self-cycle", lambda b: b.refusal("catalogue: a slot names no entry"), MISMATCH, MISMATCH, "PASS",
        False, "refusal text")
    ask("no exit 2", "bad-self-cycle", lambda b: b.refusal(cycle, exit=0), MISMATCH, MISMATCH, "PASS", False, "refusal exit")
    ask("another end", "bad-self-cycle", lambda b: b.refusal(cycle, live=dict(b.decoded, status="report")), MISMATCH, MISMATCH, "PASS", False,
        "live terminal status")
    ask("a block before the refusal", "bad-self-cycle", lambda b: b.refusal(cycle, live=b.more_blocks(pool=1, blocks=1)), "agreement", PLACE,
        "PASS", False, None)
    line = b'{"batch":"B4"}\n'
    ask("a record before the refusal", "bad-self-cycle", lambda b: b.refusal(cycle, stdout=line.hex(), live=dict(
        b.decoded, records_published=1, stdout_bytes=len(line))), MISMATCH, MISMATCH, "PASS", False, "records before a refusal")
    ask("a record claimed, and none there", "bad-self-cycle", lambda b: b.refusal(cycle, live=dict(b.decoded, records_published=1)),
        "incomplete", "incomplete", "PASS", False, "complete transport")
    ask("a failed pipe", "bad-self-cycle", lambda b: b.refusal(cycle, live=dict(b.decoded, records_published=1, stdout_transport="failed")),
        "incomplete", "incomplete", "PASS", False, "failed transport")
    ask("a record, then no storage", "bad-self-cycle", lambda b: b.refusal("record storage", exit=3, stdout=line.hex(), live=dict(
        b.decoded, records_published=1, stdout_bytes=len(line), status="incomplete")), MISMATCH, MISMATCH, "PASS", False, "published records")
    ask("no storage for the checks", "bad-self-cycle", lambda b: b.refusal("memory guard", exit=3, live=dict(b.decoded, status="incomplete")),
        "incomplete", "incomplete", "PASS", False, "unplanted resource stop")
    # The image and the offer of the faulty start itself, whose subject is another one than the frozen row's. Exit, output and
    # words are right. The launcher refuses this offer. If the plan claims it too, the launch runs, and the comparer refuses.
    b = Bench(root / "another-subject", "bad-unknown-mapped-target")
    words = b.refusal("catalogue: a handle names no entry")
    first = b.launch("frozen-plan", words, lambda s: None)
    own = S.a1_bundle.prepare(b.source, "ordinary")[1]
    b.whole = dict(b.whole, emitted_offer=dict(bytes=len(own), sha256=S.sha(own)))
    second = b.launch("own-plan", words, lambda s: None)
    seen = [first["status"], first["check"], first["capture"]["launched"], second["status"], second["exit"],
            b.judge(NEW.compare, second).get("raised")]
    want = ["MISMATCH", "A1 offer", False, "ATTESTED", 2, "ValueError: edition or variant"]
    rows.append(dict(case="an image and an offer of another subject", expected=want, observed=seen, result="pass" if seen == want else "FAIL"))

    # A plan that claims an image for a row without an offer. The launcher reads the row and stops before any child.
    b = benches["gate-base", "production"]
    kept, at = b.whole, next(r for r in ROWS if (r["control"], r["build_mode"], r["observer"]) == ("bad-dangling-literal", "production", "ordinary"))
    paths = b.source_path, b.reference_path
    b.whole = dict(kept, variant=at["variant"])
    b.source_path, b.reference_path = (E2 / at[k]["path"] for k in ("source", "stream"))
    started = []
    receipt = b.launch("no-offer", b.child(), lambda s: setattr(s, "spawn", lambda: started.append(1)))
    b.whole, (b.source_path, b.reference_path) = kept, paths
    seen = [receipt["status"], receipt["capture"]["launched"], receipt.get("comparison"), receipt.get("detail"), started]
    want = ["INCOMPLETE", False, "harness failure", "a row without an offer has no image", []]
    rows.append(dict(case="a plan for a row without an offer", expected=want, observed=seen, result="pass" if seen == want else "FAIL"))
    return rows


def tables():
    """The reference's text of every refused row has the words above, and every row without an offer stops the writer."""
    rows, hand = [], {c: t for t, names in WORDS.items() for c in names.split()}
    refused = {r["control"] for r in ROWS if r["exit"]}
    rows.append(dict(case="the refused controls", result="pass" if refused == set(hand) | set(STOPPED) else "FAIL",
                     controls=len(refused), rows=sum(bool(r["exit"]) for r in ROWS)))
    for r in ROWS:
        if not r["exit"]:
            continue
        name, source = r["control"], (E2 / r["source"]["path"]).read_bytes()
        case = dict(case="%s, %s, %s" % (name, r["build_mode"], r["observer"]))
        if name in STOPPED:
            got = NEW.build_refusal(r, source)
            seen = "%s %s" % (got["conclusion"], got["reason"])
            ok = got["row_pass"] and seen.startswith("agreement " + STOPPED[name]) and (got["launched"], got["image"]) == (False, None)
            try:
                S.a1_bundle.bundle(source, r["build_mode"], None, 0)
                ok = False
            except ValueError:
                pass
        else:
            try:
                child, text = NEW.matching(NEW.REFUSALS, r, S.FROZEN)
                seen = (child or b"m1 child: " + text.encode() + b"\r\n").decode()
            except ValueError as error:
                seen = str(error)
            ok = seen == "m1 child: " + hand[name] + "\r\n"
        rows.append(dict(case, observed=seen, result="pass" if ok else "FAIL"))
    pick = lambda c: next(r for r in ROWS if r["control"] == c)
    try:
        seen = NEW.matching([p for p in NEW.REFUSALS if "admission_mode" not in p[0]], pick("TI07"), S.FROZEN)
    except ValueError as error:
        seen = str(error)
    rows.append(dict(case="a text of the reference that the table doesn't list", observed=seen,
                     result="pass" if seen == "refusal without a counterpart" else "FAIL"))
    for name, row, start in (("a good start", "bad-dangling-literal", "gate-base"), ("a start with another fault", "bad-empty-call", "bad-dangling-literal")):
        other = pick(start)["source"]
        got = NEW.build_refusal(dict(pick(row), source=other), (E2 / other["path"]).read_bytes())
        rows.append(dict(case="no offer, but " + name, observed=[got["conclusion"], got["row_pass"], got["reason"]],
                         result="pass" if (got["conclusion"], got["row_pass"]) == (MISMATCH, False) else "FAIL"))
    return rows


def main(argv):
    if len(argv) != 1 or not Path(argv[0]).is_absolute() or Path(argv[0]).exists():
        raise SystemExit(__doc__)
    root = Path(argv[0])
    root.mkdir()
    rows = tables() + verdicts(root)
    failed = [r["case"] for r in rows if r["result"] != "pass"]
    (root / "report.json").write_text(json.dumps(dict(cases=len(rows), failed=failed, rows=rows), indent=1, ensure_ascii=False) + "\n",
                                      encoding="utf-8", newline="\n")
    for r in rows:
        if r["result"] != "pass":
            print(json.dumps(r)[:900])
    print(json.dumps(dict(cases=len(rows), failed=failed)))
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
