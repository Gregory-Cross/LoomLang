"""Replay the locked baseline, then activate one model fault at a time."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import platform

from cases import collect
from freeze import outputs
from mutations import MUTATIONS
from printer import Output


ROOT = Path(__file__).resolve().parent


def firstdiff(a, b):
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i
    return min(len(a), len(b)) if len(a) != len(b) else None


def jsdump(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n"


def group(key):
    if key.startswith("B6/"):
        return "B6-inherited-projection-model"
    if key.startswith("M"):
        return "artificial-transport-or-held-offer"
    if key.startswith("E"):
        return "new-entry-or-invalid"
    return "new-admitted-stimulus"


def check(source):
    _, cases = collect(source)
    rows = [json.loads(x) for x in (ROOT / "BASELINE.jsonl").read_text(encoding="utf-8").splitlines()]
    assert rows == list(outputs(cases)), "baseline drift"
    comparisons = []
    for fault, demand, hook, desc, premise, fn in MUTATIONS:
        ledger = []
        first = None
        for original in rows:
            cid, observer = original["id"], original["observer"]
            reaches = 0
            def one(tag, value, **facts):
                nonlocal reaches
                if tag == hook and premise(value, facts):
                    reaches += 1
                    return fn(value, facts)
                return value
            edited = Output(cases[cid], observer, one).stream()
            or_terminal = original["terminal"] or {}
            new_terminal = edited["terminal"] or {}
            core = or_terminal.get("projection") != new_terminal.get("projection")
            if or_terminal.get("kind") == "pre-entry":
                core |= or_terminal != new_terminal
            wire = original["stdout_hex"] != edited["stdout_hex"]
            physical = any(original[f] != edited[f] for f in ("exit", "stderr_hex"))
            order = original["transport_order"] != edited["transport_order"]
            assert reaches or not (core or wire or physical or order), (fault, cid)
            if reaches:
                attrs = [k for k, v in [("wire-model", wire), ("public-core-or-entry", core),
                    ("exit-or-stderr", physical), ("artificial-order", order)] if v]
                ledger.append([cid, observer, reaches, attrs])
                if attrs and first is None:
                    off = firstdiff(bytes.fromhex(original["stdout_hex"]), bytes.fromhex(edited["stdout_hex"]))
                    first = dict(id=cid, observer=observer, changing=attrs, first_byte=off)
                    if off is not None:
                        for name, row in (("ordinary_model", original), ("perturbed_model", edited)):
                            first[name] = row["stdout_hex"][max(0, 2*off-20):2*off+32]
        counts = {k: {
            "reached": sum(group(c[0]) == k for c in ledger),
            "public": sum(group(c[0]) == k and "public-core-or-entry" in c[3] for c in ledger),
            "received_or_status": sum(group(c[0]) == k and bool(set(c[3]) & {"wire-model", "exit-or-stderr"}) for c in ledger),
            "order_only": sum(group(c[0]) == k and c[3] == ["artificial-order"] for c in ledger)
        } for k in sorted({group(c["id"]) for c in rows})}
        comparisons.append(dict(id=fault, demand=demand, hook=hook, variation=desc, first=first,
                                counts=counts, reached=ledger))
    stats = {
        "observations_per_mutant": len(rows),
        "runs": len(comparisons) * len(rows),
        "mutants": len(comparisons),
        "demand_ids": sorted({r["demand"] for r in comparisons}),
        "with_changed_received_evidence": sum(any(v["received_or_status"] for v in r["counts"].values()) for r in comparisons),
        "with_changed_core": sum(any(v["public"] for v in r["counts"].values()) for r in comparisons),
        "with_changed_historical_core": sum(r["counts"]["B6-inherited-projection-model"]["public"] > 0 for r in comparisons),
        "with_changed_historical_received_model": sum(
            r["counts"]["B6-inherited-projection-model"]["received_or_status"] > 0 for r in comparisons),
        "with_changed_order_only": [r["id"] for r in comparisons if not any(v["received_or_status"] for v in r["counts"].values())
                                    and any(v["order_only"] for v in r["counts"].values())],
        "not_reached": [r["id"] for r in comparisons if not r["reached"]],
        "reached_without_observed_difference": [r["id"] for r in comparisons if r["reached"] and r["first"] is None],
        "python": platform.python_version(),
    }
    assert stats["demand_ids"] == [f"D{i:02d}" for i in range(1, 22)]
    return rows, comparisons, stats


def survivors(rows, comparisons, stats):
    out = [
        "# Reachability and survivors",
        "",
        "**INFERENCE.** The historic arm is 38 public B6 inputs plus a G39 paper copy and two observers; absent values on admission failures are not reconstructed old bytes. B16 is admission-only and has no analogous projection arm. This table uses the frozen 0190 model, not actual B6/E3 image coverage.",
        "",
        "| Synthetic change | Demand | First new changed evidence in frozen order | Where to inspect expected output |",
        "|---|---|---|---|",
    ]
    for m in comparisons:
        if m["counts"]["B6-inherited-projection-model"]["received_or_status"]:
            continue
        new = [c for c in m["reached"] if not c[0].startswith("B6/") and c[3]]
        received = [c for c in new if {"wire-model", "exit-or-stderr"}.intersection(c[3])]
        legal_docs = [c for c in received if (ROOT / "proposed" / (c[0] + ".json")).is_file()]
        ordered_legal_docs = [c for c in new if (ROOT / "proposed" / (c[0] + ".json")).is_file()]
        pick = legal_docs or received or ordered_legal_docs or new
        if pick:
            def order(c):
                p = ROOT / "proposed" / (c[0] + ".json")
                return p.stat().st_size if p.is_file() else 0, c[0], c[1] != "ordinary", c[1]
            cid, obs, _, levels = min(pick, key=order)
            where = "`BASELINE.jsonl` " + cid + " / " + obs + "; " + ", ".join(levels)
            qualifier = "proposed offer" if legal_docs else "artificial-only" if received else "chronology-only"
            cid = "`" + cid + "` (" + qualifier + ")"
        elif m["reached"]:
            cid, where = "no observed difference", "Retain as a control; no passing result."
        else:
            cid, where = "not reached", "Do not count as a detected obligation."
        out.append("| " + m["id"] + " " + m["variation"] + " | " + m["demand"] + " | " + cid + " | " + where + " |")
    out += [
        "",
        "**PROPOSED · What to run first.** 1. H04/H05: full content vs shared or conflated choice references; H04 also exposes private read dedup with unchanged content. 2. P06: repeated ordered failure arguments, one-based paths and a wide decimal natural in one start. 3. P07/P08: one boundary change distinguishes release from committed sample; compare actual output status separately. 4. P09: two live subjects are necessary for the inside-out reversal fault. 5. E03/E06/E07 and H01/H02: exact admission lines and separate decimal widths. P04/P13 address Unicode spelling and order, not an asserted implementation maximum.",
        "",
        "**INFERENCE · Surviving under complete received-byte comparison.** F64 only changes artificial transport chronology; equal final bytes and status do not identify chronology. A minimum positive control needs one record with one obtained value and separately tagged prepare/send boundaries on the real producer, paired with the same record cut before normal delivery. The complete healthy scalar is given by H01's projection; a physical receive prefix has no exact length without selecting a fixed cut. M01 and M04 illustrate short-prefix and full-byte incomplete outcomes but are not external witnesses. E3 55, 128; PROGRAM-INPUT.md 212–222.",
        "",
        "**UNSURE · Unreached control.** F71 needs a reached formed ordinal at least 2^64 in the assumed width comparison. No delivered start reaches that bound and no host counter representation was authorized; exact source-dependent bound/diagnostic needs an independently specified installation. For the hypothetical printer-only stimulus the differing decimal spelling is 18446744073709551616 versus 0 in the formed identifier, not a claim that any E3 offer can produce it. E3 59; PROGRAM-INPUT.md 84.",
        "",
        "**INFERENCE · Ranking limit.** Among candidate offers that changed received evidence, report the smallest in document bytes (ties by ID, ordinary first). Only where none changes received evidence show an artificial-only or chronology-only witness; these are not reproduced by a legal offer alone. No claim of global minimum. Where full qualified E3 bytes require missing REF passages, replay bytes in the baseline are declared model outputs.",
    ]
    return "\n".join(out) + "\n"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    args = p.parse_args()
    rows, comparisons, stats = check(args.source)
    (ROOT / "MUTATION-RESULTS.json").write_text(
        json.dumps(dict(summary=stats, rows=comparisons), ensure_ascii=False,
                   sort_keys=True, separators=(",", ":")) + "\n", encoding="utf-8"
    )
    (ROOT / "SURVIVORS.md").write_text(survivors(rows, comparisons, stats), encoding="utf-8")
    print(jsdump(stats), end="")


if __name__ == "__main__":
    main()
