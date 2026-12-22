"""Single-change desk audit for the sealed 0194 author writer.

No compiler, transport, or old repository scripts are called. A plant corrupts
one field/list in the emitted model record, never the evaluation. This tests
whether comparison to an already frozen desk trace witnesses the modeled fault,
not whether a real compiler or a general-purpose checker detects it.
"""
from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
from dataclasses import dataclass
from hashlib import sha256
import json
import pathlib
import re
import sys
from typing import Any, Callable, Iterable

ROOT = pathlib.Path(__file__).resolve().parents[1]
MAX_BASELINE_BYTES = 24 * 1024 * 1024
MAX_CASES = 500
MAX_RECORDS_PER_CASE = 256
MAX_MUTANTS = 250
MAX_NEST = 20
MISSING = object()


def wire(value: Any) -> bytes:
    """Canon consistent with E3-e for *bound* fragments; not a native byte claim."""
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                       allow_nan=False) + "\n").encode("utf-8")


def offer_bytes(value: Any) -> bytes:
    return (json.dumps(value, sort_keys=False, separators=(",", ":"), ensure_ascii=False,
                       allow_nan=False) + "\n").encode("utf-8")


def digest(b: bytes) -> str:
    return sha256(b).hexdigest()


def get(value: Any, path: tuple[str | int, ...], default: Any = MISSING) -> Any:
    for part in path:
        if isinstance(value, dict) and part in value:
            value = value[part]
        elif isinstance(value, list) and type(part) is int and 0 <= part < len(value):
            value = value[part]
        else:
            return default
    return value


def walk(value: Any, path=()) -> Iterable[tuple[tuple[str | int, ...], Any]]:
    if len(path) > MAX_NEST:
        raise ValueError("CAPPED: record path nesting")
    yield path, value
    if isinstance(value, dict):
        for k, v in value.items():
            yield from walk(v, (*path, k))
    if isinstance(value, list):
        for i, v in enumerate(value):
            yield from walk(v, (*path, i))


@dataclass(frozen=True)
class Edit:
    path: tuple[str | int, ...]
    after: Any
    reason: str
    anchor: int | None = None

    def apply(self, src: dict) -> dict:
        out = deepcopy(src)
        parent = get(out, self.path[:-1])
        leaf = self.path[-1]
        if self.after is MISSING:
            del parent[leaf]
        else:
            parent[leaf] = deepcopy(self.after)
        return out


@dataclass(frozen=True)
class Plant:
    id: str
    demands: tuple[str, ...]
    title: str
    why: str
    propose: Callable[[dict], Iterable[Edit]]


def private_records(run: dict):
    for i, record in enumerate(run["records"]):
        if record["kind"] in ("private-event", "private-structure"):
            yield ("records", i), record


def at(op: str | tuple[str, ...] | None = None, *,
       extra: Callable[[dict], bool] | None = None):
    if isinstance(op, str):
        op = (op,)
    return lambda r: (op is None or r.get("event") in op) and (extra is None or extra(r))


def fragment(at_record: dict, kind: str) -> bool:
    return any(isinstance(f, dict) and f.get("kind") == kind
               for f in at_record.get("fragments", ()))


def stop_after(r: dict) -> Any:
    return get(r, ("terminal", "stop", "after"), None)


def committed(r: dict) -> bool:
    return "commit" in r.get("terminal", {})


def is_refused(r: dict) -> bool:
    return "refusal" in r.get("terminal", {})


def record_field(test, fields: tuple[str | int, ...], transform,
                 reason: str, *, missing_sound=False):
    def make(case):
        for prefix, r in private_records(case["run"]):
            if not test(r):
                continue
            value = get(r, fields)
            if value is not MISSING:
                yield Edit(prefix + fields, transform(value), reason)
            elif missing_sound and fields and get(r, fields[:-1]) is not MISSING:
                yield Edit(prefix + fields, transform(MISSING), reason)
    return make


def fields_on_fragment(test, kind: str, field: str, transform, reason: str,
                       *, missing_sound=False):
    def make(case):
        for prefix, r in private_records(case["run"]):
            if not test(r):
                continue
            for i, f in enumerate(r.get("fragments", ())):
                if not isinstance(f, dict) or f.get("kind") != kind:
                    continue
                if field in f or missing_sound:
                    yield Edit(prefix + ("fragments", i, field),
                               transform(f.get(field, MISSING)), reason)
    return make


def edit_run_positions(test, transform, reason: str):
    def make(case):
        recs = case["run"]["records"]
        indices = [i for i, r in enumerate(recs) if test(r)]
        if indices:
            yield Edit(("records",), transform(recs, indices), reason)
    return make


def change_scalar(x):
    if type(x) is int:
        return x + 1
    if type(x) is bool:
        return not x
    if x is None:
        return []
    if type(x) is list:
        return [*x, 0]
    if type(x) is dict:
        return {**x, "mutation-paper": True}
    return x + "-paper"


def remove(_):
    return MISSING


def total(run: dict) -> list[int] | None:
    events = [r for _, r in private_records(run) if r.get("kind") == "private-event"]
    xs = [r.get("event_debit") for r in events]
    if not all(type(x) is list and len(x) == 2 and all(type(y) is int for y in x) for x in xs):
        return None
    return [sum(x[i] for x in xs) for i in (0, 1)]


def condensed(x: Any) -> Any:
    if x is MISSING:
        return {"omitted": True}
    b = wire(x)
    if len(b) <= 650:
        return x
    return {"bytes": len(b), "sha256": digest(b)}


def effect(old: dict, new: dict) -> tuple[bool, bool | None, bool]:
    static_projection = wire(old.get("projection")) == wire(new.get("projection"))
    debit_old, debit_new = total(old), total(new)
    equal_debits = None if debit_old is None or debit_new is None else debit_old == debit_new
    equal_records = wire(old["records"]) == wire(new["records"])
    return static_projection, equal_debits, equal_records


def compact_start(offer: dict) -> tuple[int, int]:
    return len(offer_bytes(offer)), sum(len(d["sites"])
        for d in offer["program"]["definitions"].values())


def first_delta(old: bytes, new: bytes) -> dict[str, Any]:
    a = next((i for i, (x, y) in enumerate(zip(old, new, strict=False)) if x != y),
             min(len(old), len(new)))
    z = max(0, a - 12)
    return {"offset0": a, "window_start_offset0": z, "before_hex": old[z:a+24].hex(),
            "after_hex": new[z:a+24].hex()}


def audit(cases, plants):
    if len(cases) > MAX_CASES or len(plants) > MAX_MUTANTS:
        raise ValueError("CAPPED: case or mutation budget")
    seen_ids = set()
    sizes = {}
    for i, case in enumerate(cases):
        k = (case["name"], case["observer"])
        if k in seen_ids:
            raise ValueError("duplicate case observer key")
        seen_ids.add(k)
        measure = compact_start(case["offer"])
        sizes[i] = (case.get("offer_size", measure[0]), measure[1])
        if len(case["run"]["records"]) > MAX_RECORDS_PER_CASE:
            raise ValueError("CAPPED: records per case")
    rows = []
    for plant in plants:
        reached, hits, equivalents = [], [], []
        for i, case in enumerate(cases):
            first = next(iter(plant.propose(case)), None)
            if first is None:
                continue
            old = case["run"]
            new = first.apply(old)
            no_public, no_total, identical = effect(old, new)
            recidx = first.path[1] if len(first.path) > 1 and isinstance(first.path[1], int) else None
            anchor = recidx if first.anchor is None else first.anchor
            record = old["records"][anchor] if anchor is not None else {}
            proof = {"index0": i, "case": case["name"], "observer": case["observer"],
                     "offer_bytes": sizes[i][0], "written_sites": sizes[i][1],
                     "path": list(first.path), "anchor_record_index0": anchor,
                     "site": record.get("site"), "visit": record.get("visit"),
                     "activation": record.get("activation"), "event": record.get("event"),
                     "trigger": first.reason,
                     "before": condensed(get(old, first.path)), "after": condensed(get(new, first.path)),
                     "public_projection_object_unchanged": no_public,
                     "recorded_summed_debit_unchanged": no_total,
                     "recorded_total_before": total(old), "recorded_total_after": total(new)}
            if not identical:
                if recidx is None:
                    a = b"".join(wire(r) for r in old["records"])
                    b = b"".join(wire(r) for r in new["records"])
                else:
                    a, b = wire(old["records"][recidx]), wire(new["records"][recidx])
                proof["diff_fragment"] = first_delta(a,b)
                hits.append(proof)
            else:
                equivalents.append(i)
            reached.append(i)
        smallest = min(hits, default=None, key=lambda p: (p["offer_bytes"], p["written_sites"], p["index0"]))
        rows.append({"id": plant.id, "demand_ids": list(plant.demands), "title": plant.title,
                     "source_reason": plant.why, "reached": reached,
                     "changed": [item["index0"] for item in hits], "equal_when_reached": equivalents,
                     "unchanged_projection_hits": sum(p["public_projection_object_unchanged"] for p in hits),
                     "unchanged_debit_hits": sum(p["recorded_summed_debit_unchanged"] is True for p in hits),
                     "undefined_debit_hits": sum(p["recorded_summed_debit_unchanged"] is None for p in hits),
                     "first_in_frozen_order": hits[0] if hits else None, "smallest_tested": smallest,
                     "outcome": "detect" if hits else "reached-equal" if reached else "not-reached"})
    return rows


def display(proof):
    if proof is None:
        return "none"
    return (f'{proof["case"]}/{proof["observer"]}, i={proof["index0"]}, '
            f'{proof["offer_bytes"]} B, site={proof["site"]}, visit={proof["visit"]}')


def markdown(result):
    out = ["# Mutation reach map", "",
           "**INFERENCE · Desk evidence.** Every trial changes one private record field/list in a copy of "
           "the frozen authored trace; it never changes execution or compiler code. A successful "
           "record mismatch here is not a claim about a deployed comparer, live tool, or native record format.", "",
           f'Frozen baseline SHA-256: `{result["baseline_sha256"]}`.',
           f'{result["cases"]} admitted-model observer cases; {result["mutants"]} plants; '
           f'{result["result_counts"].get("detect", 0)} witnessed, '
           f'{result["result_counts"].get("not-reached", 0)} not reached, '
           f'{result["result_counts"].get("reached-equal", 0)} reached but equal.', "",
           "Smallest means minimum compact-input UTF-8 bytes including final LF among the tested "
           "offers that changed the record, then written sites, then frozen index. It does not assert global minimality.",
           f'Original frozen rows excluded by the independent scope screen: {", ".join(result["excluded_original_names"])}. '
           "Only two separately frozen lexical corrections are appended. Index i is final corrected-deck order.",
           f'Among witnessed plants, {result["unchanged_projection_plants"]} have unchanged public projection in every '
           f'hit and {result["unchanged_debit_plants"]} have unchanged summed recorded debit in every hit. '
           "The corrupted record itself may contain a wrong accounting field even if true evaluation did not change.", "",
           "| Plant | Demand(s) | Reached / changed | First in frozen order | Smallest tested |",
           "|---|---|---:|---|---|"]
    for row in result["results"]:
        out += ["| " + " | ".join((f'{row["id"]} {row["title"]}', ", ".join(row["demand_ids"]),
                f'{len(row["reached"])} / {len(row["changed"])}',
                display(row["first_in_frozen_order"]), display(row["smallest_tested"]))) + " |"]
    out.extend(["", "**Interpretation.** mutation-results.json binds the original and replaced fragment "
                "or record path, event identity, first modeled byte difference, and the results of checking "
                "public projection and summed recorded debit separately. Explicit absence or an unchanged record is not a pass.", ""])
    return "\n".join(out)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--baseline", type=pathlib.Path, default=ROOT/"BASELINE.json")
    p.add_argument("--baseline-sha256", required=True,
                   help="from the separately frozen writer manifest or an immutable baseline receipt")
    p.add_argument("--writer-sha256", required=True,
                   help="the separately frozen author writer.py digest")
    p.add_argument("--erratum-sha256", required=True,
                   help="SHA-256 of independently frozen ERRATUM-INDEX.json")
    p.add_argument("--check", action="store_true", help="reproduce current outputs without modifying them")
    args = p.parse_args()
    if len(args.baseline_sha256) != 64:
        p.error("expected a SHA-256 manifest value")
    if args.baseline.stat().st_size > MAX_BASELINE_BYTES:
        p.error("CAPPED: baseline bytes")
    b = args.baseline.read_bytes()
    if digest(b) != args.baseline_sha256:
        p.error("baseline SHA mismatch")
    index = json.loads(b)
    if not isinstance(index, list) or not all(isinstance(x, dict) for x in index):
        p.error("invalid baseline format")
    er = args.baseline.parent / "ERRATUM-INDEX.json"
    raw_erratum = er.read_bytes()
    if digest(raw_erratum) != args.erratum_sha256:
        p.error("erratum index SHA mismatch")
    supplement = json.loads(raw_erratum)
    if not isinstance(supplement, list):
        p.error("invalid frozen supplement")
    from scope_audit import attest
    original_count = len(index)
    cases = []
    excluded = []
    bad_offers = {}
    total_case_bytes = 0
    for ordinal, item in enumerate([*index,*supplement]):
        if "run" in item:
            cases.append(item)
            continue
        file = item["file"]
        if not re.fullmatch(r"(?:erratum/)?records/[A-Za-z0-9_.+\-]+[.]json", file):
            p.error("unexpected frozen baseline subfile")
        recorded = args.baseline.parent / file
        total_case_bytes += recorded.stat().st_size
        if total_case_bytes > MAX_BASELINE_BYTES:
            p.error("CAPPED: cumulative frozen records")
        raw = recorded.read_bytes()
        if digest(raw) != item["sha256"]:
            p.error("baseline subfile SHA mismatch")
        c = json.loads(raw)
        if (c["name"], c["observer"]) != (item["name"], item["observer"]):
            p.error("baseline subfile identity mismatch")
        if "offer_file" in item:
            offer_file = item["offer_file"]
            if not re.fullmatch(r"(?:erratum/)?(?:offers|proposed|starts)/[A-Za-z0-9_.+\-]+[.]json", offer_file):
                p.error("unexpected frozen offer subfile")
            offer = (args.baseline.parent / offer_file).read_bytes()
            if json.loads(offer) != c["offer"]:
                p.error("frozen offer contents disagree")
            c["offer_size"] = len(offer)
        faults=attest(c["offer"])
        if faults:
            if ordinal>=original_count:
                p.error("supplement did not correct lexical scope")
            excluded.append({"name":c["name"],"faults":faults})
            bad_offers[c["name"]]=c["offer"]
        else:
            if ordinal>=original_count:
                patched=deepcopy(bad_offers[item["replaces"]])
                assert patched["program"]["definitions"]["other"]["sites"]["out"] == ["local","f.r0.p1"]
                patched["program"]["definitions"]["other"]["sites"]["out"][1]="other.r0.p1"
                patched["start"]=c["name"]
                patched["context"]["program"]=c["name"]
                if wire(patched) != wire(c["offer"]):
                    p.error("supplement changes more than one local binder and its labels")
            c["immutable_original_index0"] = ordinal if ordinal<original_count else None
            cases.append(c)
    if len(excluded) != 2 or len(supplement) != 2:
        p.error("unexpected number of malformed originals or corrections")
    writer = ROOT / "writer.py"
    if digest(writer.read_bytes()) != args.writer_sha256:
        p.error("writer SHA mismatch")
    # Re-execute only the newly authored in-packet writer, never the named repo inputs.
    sys.path.insert(0, str(ROOT))
    import writer as author_writer
    for case in cases:
        got = author_writer.run(deepcopy(case["offer"]), observer=case["observer"])
        if wire(got["records"]) != wire(case["run"]["records"]) or wire(got.get("projection")) != wire(case["run"].get("projection")):
            raise SystemExit("frozen writer drift for " + case["name"])
    sys.modules.setdefault("mutation_audit",sys.modules[__name__])
    from mutations import plants
    rows = audit(cases, plants)
    result = {"baseline_sha256": digest(b), "writer_sha256": args.writer_sha256,
              "erratum_index_sha256": digest(raw_erratum), "excluded_originals": excluded,
              "excluded_original_names": [x["name"] for x in excluded],
              "baseline_reproduced": len(cases), "cases": len(cases), "mutants": len(rows),
              "result_counts": dict(Counter(x["outcome"] for x in rows)), "results": rows,
              "unchanged_projection_plants": sum(bool(x["changed"]) and
                  x["unchanged_projection_hits"]==len(x["changed"]) for x in rows),
              "unchanged_debit_plants": sum(bool(x["changed"]) and
                  x["unchanged_debit_hits"]==len(x["changed"]) for x in rows)}
    values = {ROOT/"MUTATION-RESULTS.json": wire(result),
              ROOT/"MUTATIONS.md": markdown(result).encode("utf-8")}
    for path, value in values.items():
        if args.check:
            if path.read_bytes() != value:
                raise SystemExit(f"replay drift {path.name}")
        else:
            path.write_bytes(value)
    print(f"checked {len(rows)} plants on {len(cases)} frozen observer cases", result["result_counts"])


if __name__ == "__main__":
    main()
