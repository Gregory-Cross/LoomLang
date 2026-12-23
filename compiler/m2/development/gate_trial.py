"""The trial of the gate in the launcher: one start is released, and the same start is withheld four times.

python -B gate_trial.py stand-in NEW_DIR
    No build and no image. The child is the stand-in of a1_sparse.py, and the frozen record stands for the build's export.
    It also tries the exceptions, the names in a plan, a plan without an export, and answers that are no Enter.
python -B gate_trial.py plan NEW_DIR PLAN COMPARISON START
    A real plan of a gated run. It needs a build whose manifest has an export, and a plan with g2.export (path, bytes,
    sha256 of the record). The five launches differ only in what the launcher hands to its gate.
NEW_DIR is a fresh absolute path. Exit 0 if every case gives what is expected.
"""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
M2 = HERE.parent


def wrapped(launcher, change):
    """The launcher hands what change makes of it to the real gate. change(given) may alter the arguments of ask."""
    real = launcher.gate_order

    def gate_order(*args):
        order = real(*args)
        if order is None:
            return None
        runs, ask = order[0], order[0].ask
        def altered(entry, own, **given):
            change(given, runs)
            return ask(entry, own, **given)
        runs.ask = altered
        return order
    launcher.gate_order = gate_order


def wrong_record(given, runs):
    given["record"] = given["record"][:-1] + bytes([given["record"][-1] ^ 1])
    # The build and its manifest agree on the wrong record. The subject is the writer's, as in a real build.
    digest = runs.sha256(given["record"]).hexdigest()
    given["manifest"] = dict(given["manifest"], export=digest)


def other_image(given, runs):
    given["image"] = given["image"] + b"\0"


def other_frame(given, runs):
    given["wire"] = given["wire"][:-1] + b" \n"


def limit(given, runs):
    load = runs.load_gate
    def small(raw):
        gate = load(raw)
        gate.LIMITS = type(gate.LIMITS)(**dict(gate.LIMITS.__dict__, items=3))
        return gate
    runs.load_gate = small


FOUR = (("a wrong record", wrong_record, "verifier", "MISMATCH"), ("another image", other_image, "build", "MISMATCH"),
        ("another frame", other_frame, "receiver or verifier", None), ("a limit reached", limit, "verifier", "CAPPED"))


def held(receipt, started, part, status):
    """Nothing was sent, no child has started, and the receipt says why."""
    gate = receipt.get("gate") or {}
    return dict(withheld=gate.get("decision") == "withheld", part=gate.get("part") in part.split(" or "),
                status=status in (None, receipt["status"]) and receipt["status"] != "ATTESTED",
                reason=bool(gate.get("reason")) and receipt.get("check") == "withheld by the gate",
                input_released=receipt["input_released"] is False, authorized="release_authorized" not in receipt,
                no_child=started == 0 and "process" not in receipt and "spawn" not in receipt["events"],
                capture=receipt["capture"]["launched"] is False)


def let_go(receipt, started):
    gate = receipt.get("gate") or {}
    sent = receipt.get("actual_child_stdin") or {}
    return dict(released=gate.get("decision") == "released", attested=receipt["status"] == "ATTESTED", started=started == 1,
                input_released=receipt["input_released"] is True, frame=gate.get("frame") == {k: sent.get(k) for k in ("bytes", "sha256")},
                image=gate.get("image") == receipt["image"]["sha256"], files=len(gate.get("files", {})) == 6)


def five(launch):
    """launch(name, change) gives a receipt and the number of started children."""
    yield "released", let_go(*launch("released", None))
    for name, change, part, status in FOUR:
        yield name, held(*launch(name.replace(" ", "-"), change), part, status)


def stand_in(root):
    sys.path.insert(0, str(HERE))
    import a1_e2_rows as E
    S = E.S

    class Bench(E.Bench):
        """An E2 plan as it will be: the manifest has the export, and the plan binds the record."""
        def __init__(self, *args, export=True, **more):
            super().__init__(*args, **more)
            self.export, self.names = E.E2 / self.row["subject"]["path"] if "path" in self.row["subject"] else None, None
            if export and self.export:
                # A build that makes its own export keeps it. The frozen record is then the file that it must have written.
                self.meta = dict(dict(export=S.sha(self.export.read_bytes())), **self.meta)
                self.manifest = S.a1_bundle.encode(self.meta)
                (self.root / "manifest.json").write_bytes(self.manifest)
            else:
                self.export = None
                self.meta = {k: v for k, v in self.meta.items() if k != "export"}
                self.manifest = S.a1_bundle.encode(self.meta)
                (self.root / "manifest.json").write_bytes(self.manifest)

        def plan(self):
            plan = super().plan()
            plan["g2"].pop("export", None)
            if self.export:
                plan["g2"]["export"] = self.item(self.export)
            for part, name in (self.names or {}).items():
                plan[part]["gate"] = name
            return plan

    def launch(bench, name, change=None, arrange=None, child=None):
        started = []
        def ready(s):
            s.spawn = lambda: started.append(1)
            if change:
                wrapped(s.L, change)
            if arrange:
                arrange(s)
        receipt = bench.launch(name, child or bench.child(), ready)
        return receipt, len(started)

    base = Bench(root / "base", "TI01")
    yield from five(lambda name, change: launch(base, name, change))
    receipt, _ = launch(base, "judged")
    got = base.judge(S.NEW.compare, receipt)
    yield "the comparer passes a released run", dict(passed=got.get("row_pass") is True)
    receipt, _ = launch(base, "judged-withheld", other_image)
    got = base.judge(S.NEW.compare, receipt)
    yield "the comparer names a withheld run", dict(failed=got.get("row_pass") is False, reason=got.get("reason") == "withheld by the gate: build")

    def unlocked(s):
        def fail(item):
            raise s.L.GateError("INCOMPLETE", "pin selected file read-only")
        s.L.locked_image = fail
    receipt, started = launch(base, "unlocked", arrange=unlocked)
    yield "an image that can't be locked", dict(entry=(receipt.get("gate") or {}).get("decision") == "asked", no_child=started == 0,
                                                input_released=receipt["input_released"] is False, status=receipt["status"] == "INCOMPLETE")

    here = M2 / "integration"
    required = S.module(here / "p2_runs.py", "p2_runs_subject").EXPORT_REQUIRED
    def e1_image(given, runs):
        given["manifest"] = dict(given["manifest"], subject="0" * 64)
    yield "an image of E1 for a start of E2", held(*launch(base, "e1-image", e1_image), "build", "MISMATCH")
    receipt, _ = launch(base, "digests")
    yield "the digests are those of the files", dict(files=receipt["gate"]["files"] == {
        name: S.sha((here / name).read_bytes()) for name in ("p2_runs.py", "p2_resolve.py", "p2_verify.py", "p2_receive.py", "p2_receive_e3.py", "p2_gate.py")})
    yield "the row is named", dict(row=receipt["gate"]["row"] == "E2-A2A %s healthy/TI01 ordinary production" % base.row["fixture_key"])

    def own_bytes(s):
        """The gate releases, and the launcher then has other bytes in its hand."""
        real = s.L.through_gate
        s.L.through_gate = lambda *a: real(*a) + b" "
    receipt, started = launch(base, "own-bytes", arrange=own_bytes)
    yield "other bytes after the release", dict(stopped=receipt["status"] == "MISMATCH", started=started == 1,
                                                 check=receipt["check"] == "the bytes that the gate released",
                                                 input_released=receipt["input_released"] is False)
    def broken(given, runs):
        def fail(raw):
            raise OSError("injected")
        runs.load_gate = fail
    receipt, started = launch(base, "broken-gate", broken)
    yield "a gate that fails", held(receipt, started, "gate", "INCOMPLETE")
    def damaged(given, runs):
        whole = runs.read_gate()
        runs.read_gate = lambda: dict(whole, p2_receive_e3=b"def (")
    receipt, started = launch(base, "damaged-gate", damaged)
    entry = receipt["gate"]
    yield "a file of the gate that can't be loaded", dict(held(receipt, started, "gate", "INCOMPLETE"), loaded=entry["loaded"] is False,
                                                          digests=entry["files"].get("p2_receive_e3.py") == S.sha(b"def (") and len(entry["files"]) == 6)

    # The attempt is written before anything else of the run.
    order = []
    def watch(s):
        real, gate = s.L.write_attempt, s.L.gate_order
        s.L.write_attempt = lambda *a: (order.append("attempt"), real(*a))[1]
        s.L.gate_order = lambda *a: (order.append("gate"), gate(*a))[1]
        s.spawn = lambda: order.append("child")
    receipt, _ = launch(base, "attempt", arrange=watch)
    path = Path(receipt["attempt"]["path"])
    written = json.loads(path.read_bytes())
    yield "the attempt comes first", dict(order=order == ["attempt", "gate", "child"], same=S.sha(path.read_bytes()) == receipt["attempt"]["sha256"],
                                          row=[written["row"][k] for k in ("suite", "variant", "observer", "build_mode")] == ["E2-A2A", "healthy/TI01", "ordinary", "production"],
                                          run=written["challenge"] == receipt["capture"]["challenge"], image=written["image"] == receipt["image"]["sha256"])
    def lost(s):
        def fail(*a):
            raise KeyboardInterrupt
        s.L.gate_order = fail
    try:
        launch(base, "lost", arrange=lost)
        seen = dict(stopped=False)
    except KeyboardInterrupt:
        left = list((base.root / "lost").glob("*.attempt.json"))
        seen = dict(file=len(left) == 1 and json.loads(left[0].read_bytes())["row"]["variant"] == "healthy/TI01")
    yield "a run that is lost without a receipt", seen
    def taken(s):
        s.cwd.with_name(s.cwd.name + ".attempt.json").write_bytes(b"of an earlier run")
    receipt, started = launch(base, "taken", arrange=taken)
    yield "a folder of an earlier attempt", dict(stopped=receipt["status"] == "INCOMPLETE" and receipt["check"] == "FileExistsError", started=started == 0,
                                                 kept=(base.root / "taken/cwd.attempt.json").read_bytes() == b"of an earlier run", no_entry="attempt" not in receipt)

    # A child that speaks before it was asked.
    def early(where):
        def arrange(s):
            s.attest = lambda: S.time.sleep(0.3)
            script = base.script.read_text(encoding="utf-8")
            word = {"stdout": 'os.write(1, b"early\\n")', "stderr": 'os.write(2, b"early\\n")', "live": 'os.write(int(msvcrt.open_osfhandle(int(os.environ["LOOM_M2_LIVE"]), 1)), b"early\\n")'}[where]
            s.child_text = script
            base.script.write_text(script.replace('ready = pipe("LOOM_M1_READY")\n', 'ready = pipe("LOOM_M1_READY")\n' + word + "\n"), encoding="utf-8")
        return arrange
    script = base.script.read_text(encoding="utf-8")
    for where in ("stdout", "stderr", "live"):
        receipt, started = launch(base, "early-" + where, arrange=early(where))
        base.script.write_text(script, encoding="utf-8")
        count = receipt.get("before_release") or {}
        yield "early output on " + where, dict(status=receipt["status"] == "MISMATCH", check=receipt["check"] == "output before the input was released", started=started == 1,
                                               count=count == dict(dict(stdout=0, stderr=0, live=0), **{where: 6}), input_released=receipt["input_released"] is False,
                                               authorized="release_authorized" not in receipt, sent=not (receipt.get("actual_child_stdin") or {}).get("bytes"))

    # The byte limit of a stream, met exactly and passed by one. What lies beyond it is unknown, and the receipt says so.
    whole = len(base.reference)
    for name, bytes_, capped in (("met", whole, False), ("passed by one", whole - 1, True)):
        receipt, _ = launch(base, "limit-" + name.replace(" ", "-"), arrange=lambda s, n=bytes_: setattr(s.L, "LIMIT", n))
        got = receipt["stdout"]
        yield "the byte limit " + name, dict(capped=got["capped"] is capped, status=receipt["status"] == ("CAPPED" if capped else "ATTESTED"),
                                              discarded=got["discarded"] == ("unknown" if capped else 0), read=got["read"] == whole or capped and got["read"] >= bytes_ + 1,
                                              kept=got["bytes"] == bytes_, passed=(base.judge(S.NEW.compare, receipt).get("row_pass") is True) != capped)
    def another_row(given, runs):
        given["row"] = dict(given["row"], variant="healthy/other")
    yield "a release for another row", held(*launch(base, "other-row", another_row), "gate", "INCOMPLETE")

    same = []
    launch(base, "two-sources", lambda given, runs: same.append((given["frame"] == given["wire"], given["frame"] is given["wire"])))
    yield "the frame is read from the frozen file", dict(own_bytes=same == [(True, False)])

    kept = base.export
    base.export = base.source_path
    yield "the plan binds another record", held(*launch(base, "bound-record"), "build", "MISMATCH")
    base.export = None
    yield "the plan binds no record", held(*launch(base, "no-record"), "build", "MISMATCH")
    base.export = kept

    for name, names, detail in (("an unknown gate", dict(a1="p2-gate-2", g2="p2-gate-2"), "doesn't know"),
                                ("a gate in one part", dict(a1="p2-gate-1"), "one part only")):
        base.names = names
        receipt, started = launch(base, name.replace(" ", "-"))
        yield name, dict(stopped=receipt["status"] == "INCOMPLETE", check=receipt["check"] == "kind of this run", detail=detail in receipt["detail"],
                         no_child=started == 0, input_released=receipt["input_released"] is False, no_entry="gate" not in receipt)
    base.names = dict(a1="p2-gate-1", g2="p2-gate-1")
    yield "the known gate", let_go(*launch(base, "known"))

    today = Bench(root / "today", "TI01", export=False)
    receipt, started = launch(today, "plan")
    yield ("a plan without an export", held(receipt, started, "build", "MISMATCH")) if required else ("today's plan without an export", dict(attested=receipt["status"] == "ATTESTED", started=started == 1, no_entry="gate" not in receipt,
                                                  passed=today.judge(S.NEW.compare, receipt).get("row_pass") is True))
    today.names = base.names
    yield "the gate is ordered and there is no export", held(*launch(today, "ordered"), "build", "MISMATCH")

    for control, answer in (("gate-handle", "Report"), ("gate-handle-C", "Several"), ("gate-base", "Enter")):
        bench = Bench(root / control, control)
        child = bench.refusal(next(t for t in E.WORDS if "2 pre-" in t)) if answer == "Several" else None
        receipt, started = launch(bench, "run", child=child)
        yield answer, dict(let_go(receipt, started), answer=(receipt["gate"].get("answer") or {}).get("type") == answer,
                           passed=bench.judge(S.NEW.compare, receipt).get("row_pass") is True)
    # The launcher's writer has no offer yet for TI07, gate-b4 and gate-b8. p2_runs_test.py has their rows.
    for control, text, reason in (("bad-self-cycle", "catalogue: an entry contains itself", "a frozen refusal"),
                                  ("bad-malformed-selection", E.DECODER, "a frozen refusal")):
        bench = Bench(root / control, control)
        receipt, started = launch(bench, "run", child=bench.refusal(text))
        yield "excepted: " + control, dict(decision=receipt["gate"]["decision"] == "excepted", reason=receipt["gate"]["reason"] == reason,
                                           started=started == 1, passed=bench.judge(S.NEW.compare, receipt).get("row_pass") is True)


def real(root, plan_path, comparison, start):
    sys.path.insert(0, str(HERE))
    from stream_compare import setup
    launcher, _ = setup(M2)
    plan = launcher.read_plan(Path(plan_path), launcher.digest(Path(plan_path).read_bytes()))
    static = launcher.read_json(launcher.checked_file(dict(path=comparison, bytes=Path(comparison).stat().st_size,
                                                           sha256=launcher.digest(Path(comparison).read_bytes()))))
    if "export" not in plan["g2"]:
        raise SystemExit("this plan binds no record (g2.export); the trial needs a build with an export")
    original, order, native = Path(start).read_bytes(), launcher.gate_order, launcher.subprocess

    def launch(name, change):
        started = []
        def popen(*args, **options):
            started.append(1)
            return native.Popen(*args, **options)
        launcher.gate_order = order
        launcher.subprocess = SimpleNamespace(**dict(vars(native), Popen=popen))
        if change:
            wrapped(launcher, change)
        try:
            receipt = launcher.run(plan, static, original, plan["a1"]["observer"], root / name, control=plan["a1"]["plant"])
        finally:
            launcher.gate_order, launcher.subprocess = order, native
        (root / (name + ".json")).write_text(json.dumps(receipt, indent=1), encoding="utf-8", newline="\n")
        return receipt, len(started)
    yield from five(launch)


def main(argv):
    modes = {("stand-in", 2): stand_in, ("plan", 5): real}
    if len(argv) < 2 or (argv[0], len(argv)) not in modes or not Path(argv[1]).is_absolute() or Path(argv[1]).exists():
        raise SystemExit(__doc__)
    root = Path(argv[1])
    root.mkdir()
    rows = [dict(case=name, failed=[k for k, ok in seen.items() if ok is not True], seen=seen) for name, seen in modes[argv[0], len(argv)](root, *argv[2:])]
    (root / "report.json").write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8", newline="\n")
    failed = [row for row in rows if row["failed"]]
    for row in failed:
        print(row["case"], row["failed"])
    print(json.dumps(dict(cases=len(rows), failed=len(failed))))
    return int(bool(failed) or len(rows) < 5)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
