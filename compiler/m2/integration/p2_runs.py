"""Which runs need the gate, what the launcher hands to it, what a receipt says of it, and how runs are counted.

The kind of a run is computed from its frozen row, its build mode, its plant and its control. A plan may order the gate by
name; the name is an order and no evidence. A run is gated only if its receipt holds the gate's release.
"""

from dataclasses import fields, is_dataclass
from hashlib import sha256
import json
from pathlib import Path
import sys
import time
from types import ModuleType


NAME = "p2-gate-1"
MODULES = ("p2_resolve", "p2_verify", "p2_receive", "p2_receive_e3", "p2_gate")
# The build makes an export since the commit that brought the gate into the launcher. p2_runs_test.py ties the two.
EXPORT_REQUIRED = True
MODES = ("production", "development")
A1_PROFILES = ("a1-add-pair", "b13-pair", "b2-pair", "b3-pair", "unknown-pair")
E2_SUITES = ("E2-A2A", "E2-A2B")
E2_PROFILES = ("a2-pair", "a2-tuple-pair")
# Each table of E3 has one profile, and no row with another one.
E3_SUITES = {"E3-A3A": "a3a-pair", "E3-A3B": "a3b-pair", "E3-A3A-LONG": "a3a-pair", "E3-A3B-LONG": "a3b-pair"}
# PROPOSED: the names of the tables of E4. While such a table is not in the tree, or has not this row, no run of it gets its input. This holds
# for a long row too, although stream_compare.py takes its row from the place that the plan names.
E4_SUITES = {"E4-A4": "a4-pair", "E4-A4-LONG": "a4-pair"}
LATER_SUITES = {**E3_SUITES, **E4_SUITES}
# Frozen rows of E2 whose start has another profile. The receiver has no way for them.
OUTSIDE = {"TI07": "b2-pair", "gate-b4": "b4-pair", "gate-b8": "b8-pair", "grounds-5": "unregistered", "grounds-5b": "unregistered"}
PLANT, C29A, NO_OFFER = "a planted image", "control 29a", "a row without a frozen offer"
UNKNOWN, REFUSAL = "the unknown profile", "a frozen refusal"
# The closed list. A reason that is not here is no exception.
EXCEPTIONS = (PLANT, C29A, NO_OFFER, UNKNOWN, "TI07", "gate-b4", "gate-b8", REFUSAL)
IDENTITY = ("suite", "fixture_key", "variant", "observer", "build_mode")


def _need(good, why):
    if not good:
        raise ValueError(why)


def _bound(raw):
    return dict(bytes=len(raw), sha256=sha256(raw).hexdigest())


def _same(raw, binding):
    return type(raw) is bytes and type(binding) is dict and _bound(raw) == {k: binding.get(k) for k in ("bytes", "sha256")}


def identity(row):
    return " ".join(row[name] for name in IDENTITY)


def family(row, mode):
    """A-1, E2, E3 or E4. A run that is none of them stops: a new edition must be entered here first."""
    _need(mode in MODES, "a run of no known kind: build mode")
    suite, profile = row.get("suite"), row.get("profile")
    if suite in E2_SUITES:
        _need(profile in E2_PROFILES or profile is not None and OUTSIDE.get(row.get("control")) == profile, "a run of no known kind: profile of E2")
        _need(row.get("build_mode") == mode, "a run of no known kind: mode of another row")
        return "E2"
    if suite in LATER_SUITES:
        edition = "E4" if suite in E4_SUITES else "E3"
        _need(profile == LATER_SUITES[suite], "a run of no known kind: profile of " + edition)
        _need(row.get("build_mode") == mode, "a run of no known kind: mode of another row")
        return edition
    _need(profile in A1_PROFILES, "a run of no known kind: profile")
    return "A-1"


def untabled(row):
    """Why no table of stored starts stands behind this row of E4, or None. A row says itself what a right run of it is. So one that somebody
    wrote for a run, and that nobody froze before the build, must not release anything."""
    if row["suite"] not in E4_SUITES:
        return None
    try:
        rows = json.loads((Path(__file__).resolve().parents[1] / "frozen/A1/addenda" / row["suite"] / "CONTROLS.json").read_bytes())["rows"]
    except FileNotFoundError:
        return "there is no table of stored starts " + row["suite"] + " in this tree"
    except (OSError, ValueError, KeyError, TypeError) as error:
        return "the table of stored starts " + row["suite"] + " can't be read: " + type(error).__name__
    # What a launch adds to its row is not in the table, so each member that the table has must be the same here.
    same = [kept for kept in rows if type(kept) is dict and all(kept.get(name) == row.get(name) for name in IDENTITY)] if type(rows) is list else []
    if len(same) != 1 or not all(name in same[0] for name in ("source", "emitted_offer", "stream", "profile", "exit", "reference_stderr")) \
            or any(row.get(name) != value for name, value in same[0].items()):
        return "this row is not in the table of stored starts " + row["suite"]
    return None


def exception(row, stderr, plant=None, control=None):
    """The reason from the closed list why this run of E2, E3 or E4 goes without the gate, or None. stderr: the row's frozen file."""
    if plant is not None:
        return PLANT
    if control is not None:
        _need(control == "29a", "a run of no known kind: control")
        return C29A
    if "sha256" not in row["emitted_offer"]:
        return NO_OFFER
    if row["suite"] not in LATER_SUITES and row["profile"] not in E2_PROFILES:
        # family() has tied the control to the profile. grounds-5 has no offer, so it does not get here.
        return UNKNOWN if row["profile"] == "unregistered" else row["control"]
    _need(_same(stderr, row["reference_stderr"]), "other bytes than the row's reference_stderr")
    # A start with several faults has a record and an answer of the judge. It goes through the gate, not around it.
    if row["exit"] and b" pre-entry faults" not in stderr:
        return REFUSAL
    return None


def silent(row):
    """Does the row say that the program has a ground of its own? Such a run is asked at the gate like any other, and counted apart."""
    return row["suite"] in E3_SUITES and row.get("only_reports") is True


def ordered(plan):
    """Does the plan name the gate? A name that this launcher doesn't know stops, and so does a name in one part only."""
    names = [plan[part].get("gate") for part in ("a1", "g2") if part in plan]
    _need(all(name is None or name == NAME for name in names), "the plan names a gate that this launcher doesn't know")
    _need(len(set(names)) < 2, "the plan names the gate in one part only")
    return NAME in names


def order(plan, row, manifest, control, load):
    """What the launcher must do: None (this run is as before the gate), or an entry for the receipt.

    row is None for a run without a frozen row. load(name) gives the bytes of a file that the row binds, or None.
    """
    named = ordered(plan)
    if row is None:
        _need(not named, "the plan names the gate for a run without a frozen row")
        return None
    # prepared_input compares the plan's profile with that of the start. So a row of another start can't choose the kind.
    _need(plan["a1"].get("profile") == row.get("profile"), "a run of no known kind: the plan has another profile than the row")
    kind = family(row, plan["a1"]["mode"])
    if kind == "A-1":
        _need(not named, "the plan names the gate for a run of A-1")
        return None
    if not (named or EXPORT_REQUIRED or "export" in manifest):
        return None
    start = dict(gate=NAME, kind=kind, row=identity(row))
    lost = untabled(row)
    if lost:
        return dict(start, decision="asked", table=lost)  # and `ask` withholds it, also if the row would have an exception
    # The plant of an A1 plan is its control too.
    plant = plan["a1"]["plant"]
    reason = exception(row, load("reference_stderr"), plant, None if control == plant else control)
    return dict(start, decision="asked") if reason is None else dict(start, decision="excepted", reason=reason)


def read_gate():
    """The bytes of each file of the gate, or None for one that can't be read."""
    here, raw = Path(__file__).resolve().parent, {}
    for name in MODULES:
        try:
            raw[name] = (here / (name + ".py")).read_bytes()
        except OSError:
            raw[name] = None
    return raw


def load_gate(raw):
    """The gate, made from the bytes whose digests go into the receipt. The caller's own imports stay as they are."""
    here = Path(__file__).resolve().parent
    kept = {name: sys.modules.get(name) for name in MODULES}
    try:
        for name in MODULES:
            _need(raw[name] is not None, "no file of the gate: " + name + ".py")
            module = sys.modules[name] = ModuleType(name)
            module.__file__ = str(here / (name + ".py"))
            exec(compile(raw[name], module.__file__, "exec"), module.__dict__)
        return sys.modules["p2_gate"]
    finally:
        for name, module in kept.items():
            if module is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = module


def shown(value, depth=6):
    """An answer as JSON. Long bytes and texts are named by size and digest and shown from their start."""
    if value is None or type(value) in (bool, int):
        return value
    if type(value) is str:
        return value if len(value) <= 2000 else dict(_bound(value.encode("utf-8", "surrogatepass")), first=value[:2000])
    if type(value) is bytes:
        return dict(_bound(value), hex=value[:2000].hex())
    if not depth:
        return "deeper: " + type(value).__name__
    if is_dataclass(value):
        return dict(type=type(value).__name__, **{f.name: shown(getattr(value, f.name), depth - 1) for f in fields(value)})
    if type(value) in (tuple, list):
        rest = ["and %d more" % (len(value) - 100)] if len(value) > 100 else []
        return [shown(v, depth - 1) for v in value[:100]] + rest
    if type(value) is dict:
        return {str(k): shown(v, depth - 1) for k, v in list(value.items())[:100]}
    return type(value).__name__


def ask(entry, own, *, wire, row, start, frame, record, manifest, approved, image):
    """Ask the gate once and fill entry. Returns the frozen frame, or None. entry says why, also after an exception.

    own is the digest of this file as the launcher read it.
    """
    began = time.perf_counter()
    given = dict(wire=wire, start=start, frame=frame, record=record)
    entry.update(decision="withheld", part="gate", reason="no answer", loaded=False, image=sha256(image).hexdigest(), files={"p2_runs.py": own},
                 given={k: None if v is None else _bound(v) for k, v in given.items()}, export=shown(manifest.get("export")))
    try:
        # The digests stand in the receipt before any of these bytes run, so a fault while they load leaves them there.
        raw = read_gate()
        entry["files"].update({name + ".py": None if data is None else sha256(data).hexdigest() for name, data in raw.items()})
        gate = load_gate(raw)
        entry["loaded"] = True
        lost = untabled(row)
        if lost:
            entry.update(part="row", reason=lost, status="INCOMPLETE")
            return None
        answer = gate.release(row=row, manifest=manifest, approved=approved, image=image, **given)
        if type(answer) is gate.Withheld:
            entry.update(part=answer.part, reason=answer.reason, detail=shown(answer.detail))
            detail = answer.detail
            capped = answer.part == "limit" or str(getattr(detail, "reason", "")).startswith("CAPPED")
            entry["status"] = "CAPPED" if capped else "MISMATCH" if answer.part == "build" or type(detail).__name__ == "Mismatch" else "INCOMPLETE"
            return None
        only = type(answer) is gate.OnlyReports
        _need(only or type(answer) is gate.Release, "the gate gave no answer of its own")
        _need(only == silent(row), "a release of another kind than the row's")
        _need((answer.identity if only else answer.purchase.identity) == entry["row"] == identity(row), "a release for another row")
        _need(answer.image == entry["image"], "a release for another image")
        _need(type(answer.frame) is bytes and _same(answer.frame, row["emitted_offer"]), "a release of other bytes than the row's")
        entry.update(decision="only reports" if only else "released", frame=_bound(answer.frame), answer=shown(answer.answer))
        del entry["part"], entry["reason"]
        return answer.frame
    except Exception as error:
        entry.update(decision="withheld", part="gate", reason=type(error).__name__ + ": " + str(error)[:2000], status="INCOMPLETE")
        return None
    finally:
        entry["seconds"] = round(time.perf_counter() - began, 3)


def account(rows, attempts, receipts, selected):
    """Every attempt once: selected, repeated, refused or pending. And the texts for `aside` of `table`, so that nobody types them.

    attempts: the bytes of the attempt files, which the launcher writes before it does anything. receipts: every receipt that exists.
    selected: the digests of the attempts whose receipts go into the table. An attempt that has no receipt is pending: it runs still, or it
    is lost. A refused one ended before any input was released. A repeated one ran, and another run of its row was selected or none was."""
    names = [[row.get(name) for name in IDENTITY] for row in rows]
    known = {sha256(raw).hexdigest(): json.loads(raw) for raw in attempts}
    _need(len(known) == len(attempts), "one attempt is there twice")
    ended, early = {}, 0
    for receipt in receipts:
        if "attempt" not in receipt:
            # It ended before its row was known, for example because the plan was damaged. So it is no attempt at a row.
            _need(receipt.get("input_released") is False and "process" not in receipt, "a run without an attempt")
            early += 1
            continue
        name = receipt["attempt"]["sha256"]
        _need(name in known, "a receipt of an attempt that is not there")
        _need(name not in ended, "two receipts of one attempt")
        challenge = (receipt.get("capture") or {}).get("challenge")
        _need(challenge == known[name]["challenge"], "a receipt of another attempt")
        ended[name] = receipt
    _need(len(set(selected)) == len(selected) and set(selected) <= set(ended), "a selected attempt without a receipt, or one selected twice")
    counts, aside, taken = dict(selected=0, repeated=0, refused=0, pending=0), {}, set()
    for name, attempt in known.items():
        of = [attempt["row"][part] for part in IDENTITY]
        _need(names.count(of) == 1, "an attempt at no row, or at more than one")
        index = names.index(of)
        if name in selected:
            _need(index not in taken, "two selected attempts at one row")
            taken.add(index)
            counts["selected"] += 1
            continue
        word = "pending" if name not in ended else "refused" if ended[name].get("input_released") is False else "repeated"
        counts[word] += 1
        aside.setdefault(index, []).append(word + " " + name)
    return dict(counts, attempts=len(known), before_its_row_was_known=early, no_run_selected=sorted(set(aside) - taken), aside=aside)


# "only reports": the gate's judge found a ground of the program itself. No Match, so never beside the gated runs.
PARTS = ("gated and passed", "gated and failed", "only reports and passed", "only reports and failed", "withheld", "excepted", "not run")


def _entry(row, receipt, passed, files, stderr):
    """The part of the table for one run of a row of E2, E3 or E4, and the reason. None: a run from before the gate.
    An entry that doesn't hold is no failed run and no passed one: nothing is counted with it."""
    entry = receipt.get("gate")
    if entry is None:
        return None, None
    name = identity(row)
    _need(entry.get("gate") == NAME and entry.get("row") == name, "a gate entry of another gate or row: " + name)
    decision = entry.get("decision")
    if decision == "excepted":
        reason = entry.get("reason")
        _need(reason in EXCEPTIONS, "an exception outside the closed list: " + name)
        # What the row itself says must be what the receipt says. A plant and control 29a lie outside the row.
        if reason == PLANT:
            _need(receipt.get("control") not in (None, "29a"), "an exception that the run doesn't show: " + name)
        elif reason == C29A:
            _need(receipt.get("control") == "29a", "an exception that the run doesn't show: " + name)
        else:
            _need(reason == exception(row, stderr(row)), "an exception that the row doesn't show: " + name)
        return "excepted", reason
    if decision == "asked":
        # It ended after its kind was known and before the gate was asked, for example because the image could not be locked.
        _need(not passed and receipt.get("input_released") is False and "process" not in receipt, "a run without a decision that passed or ran: " + name)
        return "withheld", "the gate was not asked"
    if decision == "withheld":
        _need(not passed and receipt.get("input_released") is False and "process" not in receipt, "a withheld run that passed or ran: " + name)
        if entry.get("loaded") is False:
            # A file of the gate is missing or broken, so its digests can't be those of the commit. This is one failed run of its
            # row. It says nothing about the other runs, and it can only add a failure, never hide one.
            return "withheld", "the gate could not be loaded"
    _need(entry.get("files") == files, "a run with another gate: " + name)
    if decision == "withheld":
        return "withheld", "%s: %s" % (entry.get("part"), entry.get("reason")) if entry.get("part") == "image" else str(entry.get("part"))
    _need(decision in ("released", "only reports"), "a gate entry without a decision: " + name)
    _need((decision == "only reports") == silent(row), "a release of another kind than the row's: " + name)
    word = "only reports" if decision == "only reports" else "gated"
    _need(exception(row, stderr(row)) is None, "a release for a row that has an exception: " + name)
    offer = {k: row["emitted_offer"][k] for k in ("bytes", "sha256")}
    _need(entry.get("frame") == offer and entry.get("image") == receipt["image"]["sha256"], "a release of other bytes or for another image: " + name)
    if not passed:
        return word + " and failed", None
    sent = receipt.get("actual_child_stdin") or {}
    _need(receipt.get("status") == "ATTESTED" and receipt.get("input_released") is True
          and {k: sent.get(k) for k in offer} == offer, "a passed run that took other bytes than the released ones: " + name)
    return word + " and passed", None


def table(rows, runs, files, stderr, older=(), aside=None):
    """Every frozen row once, by kind. rows: rows of CONTROLS.json. runs: index of a row -> (receipt, row_pass), one run each.

    A row without a frozen offer has no launch: its run is (None, the verdict on its build). files: the digests of the gate's
    files in the commit that is measured, by file name. stderr(row): the bytes of the row's reference_stderr. A run without a frozen row has no place here.
    older: the indices of the runs that a launcher older than the gate made. Without an entry and not named there, a run is not counted.
    aside: index of a row -> texts, one for each run of it that is not in runs, because it was repeated, interrupted or lost. The table shows them.
    """
    aside = aside or {}
    _need(set(runs) | set(older) | set(aside) <= set(range(len(rows))), "a run without a row")
    _need(set(older) <= set(runs), "an older run that is not there")
    _need(all(texts and all(type(text) is str and text for text in texts) for texts in aside.values()), "a run set aside without a reason")
    out = {}
    for index, row in enumerate(rows):
        kind = family(row, row.get("build_mode") or "production")
        gated = kind != "A-1"
        parts = [part for part in PARTS if kind == "E3" or not part.startswith("only reports")] if gated else ("passed", "failed", "not run")
        t = out.setdefault(kind, dict({"rows": 0}, **dict.fromkeys(parts, 0)))
        t["rows"] += 1
        if index not in runs:
            t["not run"] += 1
            continue
        receipt, passed = runs[index]
        _need(type(passed) is bool, "a verdict that is no truth value")
        word = "passed" if passed else "failed"
        if not gated:
            # A run without a receipt is none: it was lost, and belongs into aside. A row of A-1 always has an image.
            _need(type(receipt) is dict, "no receipt for a run of A-1: row %d" % index)
            _need(receipt.get("gate") is None, "a gate entry for a run of A-1")
            t[word] += 1
            continue
        if receipt is None:
            _need("sha256" not in row["emitted_offer"], "no receipt: " + identity(row))
            part, reason = "excepted", NO_OFFER
        else:
            part, reason = _entry(row, receipt, passed, files, stderr)
            if part is None and index not in older and not passed and receipt.get("input_released") is False and "process" not in receipt:
                # It ended before its kind was known, for example because the manifest is another build's. So the row says what the run
                # was to be. An older run that nobody named lands here too: that can only add a failure, never hide one.
                reason = exception(row, stderr(row))
                part = "withheld" if reason is None else "excepted"
                reason = reason or "the kind of the run was not known"
        _need((part is None) == (index in older), "a run without an entry, or an older run with one: " + identity(row))
        if part is None:
            # It keeps its count under its own name, and the row still waits for its gated run.
            t["not run"] += 1
            before = out.setdefault(kind + ", before the gate", dict(rows=0, passed=0, failed=0))
            before["rows"] += 1
            before[word] += 1
            continue
        t[part] += 1
        if part == "withheld":
            # A withheld run is a failed run of its row. The reasons are shown beside the count and add nothing to it.
            why = t.setdefault("withheld because", {})
            why[reason] = why.get(reason, 0) + 1
        elif reason is not None:
            of = t.setdefault("exceptions", {}).setdefault(reason, dict(passed=0, failed=0))
            of[word] += 1
    for name, t in out.items():
        _need(t["rows"] == sum(n for k, n in t.items() if k not in ("rows", "exceptions", "withheld because")), "the parts don't add up: " + name)
    if aside:
        out["set aside"] = {index: list(texts) for index, texts in sorted(aside.items())}
    return out
