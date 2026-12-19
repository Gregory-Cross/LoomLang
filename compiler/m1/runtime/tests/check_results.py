"""Check one stand-alone runtime test execution against the sealed M1 input packet."""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

from make_inputs import checked, read_json


def require(value, why):
    if not value:
        raise ValueError(why)


def case_bytes(path):
    # These component receipts are tiny. Report a larger selection as capped.
    with path.open("rb") as f:
        content = f.read(1_000_001)
    require(len(content) <= 1_000_000, f"CAPPED component receipt {path}")
    return content


def decoded(raw):
    return [json.loads(line) for line in raw.splitlines()]


def canonical(records):
    return b"".join(json.dumps(r, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
                    + b"\n" for r in records)


def check_steps(doc, observer, records):
    if records[0]["kind"] == "pre-entry":
        require(len(records) == 1 and "projection" not in records[0], "pre-entry output")
        return
    work, construction = doc["grant"]["W"], doc["grant"]["C"]
    paid = []
    selected = None
    cut = False
    for r in records[:-1]:
        require(not cut and r["kind"] == "private-event" and r["observer"] == observer, "event order")
        count = len(paid)
        require(r["balances_before"] == [work - count, construction], "actual prior balance")
        require(r["committed_prefix_before"] == count and r["requested"] == [1, 0], "prefix / quote")
        if r["event"] == "call":
            prepayment = r["fragments"][0]["prepayment"]
            require(len(prepayment) == 2, "two call positions")
            for j, ticket in enumerate(prepayment):
                require(ticket["position"] == j + 1, "paid argument position")
                witness = ticket["paid_event"]
                origin = paid[witness["commit_ordinal"] - 1]
                require(witness == origin["terminal"]["commit"] and
                        ticket["reference"] == origin["source"]["reference"] and
                        r["source"]["child_sites"][j] == origin["occurrence"], "actual earlier read")
            require(prepayment[0]["paid_event"] != prepayment[1]["paid_event"], "aliased tickets")
        if r["pending_arguments"]:
            pending, = r["pending_arguments"]
            require(pending["position"] == len(pending["completed"]) + 1 and
                    pending["child"] == r["occurrence"], "ordered pending prefix")
        if count < work:
            require([x["phase"] for x in r["fragments"]] == ["Quote","WorkCheck","Hold","Stage","Commit"],
                    "funded fragment order")
            require(r["terminal"]["commit"]["commit_ordinal"] == count + 1, "commit identity")
            paid.append(r)
            if [r["definition"],r["occurrence"],r["visit"]] == doc["selection"]:
                selected = [work - len(paid), construction]
        else:
            cut = True
            require([x["phase"] for x in r["fragments"]] == ["Quote","WorkCheck"] and
                    r["event_debit"] == [0,0] and r["attempted_debit"] is None and
                    r["deficits"] == [1,0] and r["terminal"]["stop"]["limiting_scope"] == "serial-root",
                    "first unpaid event")
        require(r["settled"] == [work-len(paid),construction] and
                r["committed_prefix_after"] == len(paid), "settlement")
    end = records[-1]
    proj = end["projection"]
    require(end["kind"] == "public-projection" and proj["public_actions"] == [] and
            proj["later_readable_state"] == {}, "projection")
    if cut:
        require(proj["stop"] == {"axis":"work"} and end["private_projection_accesses"] == [], "cut projection")
    else:
        require(len(end["private_projection_accesses"]) == 1, "one paid result payload")
        access, = end["private_projection_accesses"]
        require(access["reference"] == paid[-1]["source"]["reference"] and
                proj["result"] == doc["pool"][access["reference"]], "project the returned box")
    if observer == "linked-exact":
        require(proj["available"] == (selected if selected is not None else [work-len(paid),construction])
                and proj["selected_debit"] == ([1,0] if selected is not None else [0,0]), "sample at commit")
    else:
        require("available" not in proj and "selected_debit" not in proj, "ordinary field absence")


def numbered(path):
    return [[*line.split("\t")] for line in path.read_text(encoding="utf-8").splitlines()]


def owners(audit):
    counts, live = Counter(), {}
    for row in audit:
        kind = row[0]
        if kind not in ("pool-acquire","read-acquire","read-release","pool-release",
                        "read-rollback","close-unwind","return-to-caller","return-to-projection","projection-read"):
            continue
        _, token, key, total = row
        if kind in ("pool-acquire","read-acquire"):
            counts[key] += 1
            if kind == "read-acquire":
                require(token not in live, "duplicate acquisition")
                live[token] = key
        elif kind in ("read-release","pool-release","read-rollback","close-unwind"):
            counts[key] -= 1
            if kind != "pool-release":
                require(live.pop(token) == key, "released owner reference")
        else:
            require(live.get(token) == key, "move or projection without the acquired owner")
        require(counts[key] == int(total) and counts[key] >= 0, "reference count")
    require(not live and not any(counts.values()), "unreleased owner")
    require(all(r[0] != "close-unwind" for r in audit), "caller relied on emergency cleanup")


def check(packet, results, development):
    roster = read_json(packet/"piece-0"/"PURCHASES.json")
    purchases = roster["acceptance"] + roster["separate_controls"]
    require(len(purchases) == 57, "selection")
    stats = numbered(results/"stdout.txt")
    expected = 87 if development else 86
    require(len(stats) == expected and [int(r[0]) for r in stats] == list(range(expected)), "case selection")
    require(not (results/"stderr.txt").read_bytes(), "unexpected native stderr")
    streams, audits, modes, summary = {}, {}, {}, []
    for i, status in enumerate(stats):
        if i < len(purchases):
            require(len(status) == 4 and status[1] == "roster", f"roster status row {i}")
        mode = status[1]
        src = results/f"case-{i:03d}.jsonl"
        raw = case_bytes(src)
        rec = decoded(raw)
        require(canonical(rec) == raw, f"compact sorted UTF-8/LF at {i}")
        if development:
            audit = numbered(results/f"case-{i:03d}.audit")
            owners(audit)
            audits[i] = audit
        streams[i] = (raw, rec)
        if i < len(purchases):
            row = purchases[i]
            key = row["label"]
            doc = checked(packet,row["original_document"])
            require(rec and all(r["start"] == doc["start"] and r["batch"] == doc["batch"] and
                                r["observer"] == row["observer"] for r in rec), f"purchase key {key}")
            check_steps(doc,row["observer"],rec)
            # m1_status after final release, including projection of a work cut.
            expected_status = "2" if rec[-1]["kind"] == "pre-entry" else "6"
            require(status[2] == expected_status, f"{key}: expected roster status {expected_status}")
            ref = row["reference"]
            if ref["status"] == "OBSERVED STORED":
                require(ref["bytes"] <= 1_000_000, "CAPPED frozen interval")
                with Path(ref["stream"]).open("rb") as f:
                    f.seek(ref["offset"])
                    frozen = f.read(ref["bytes"])
                require(hashlib.sha256(frozen).hexdigest() == ref["sha256"], "frozen interval digest")
                if raw != frozen:
                    at = next((j for j,(a,b) in enumerate(zip(raw,frozen)) if a != b), min(len(raw),len(frozen)))
                    raise ValueError(f"{key} first differing byte {at}: {raw[at:at+45]!r} / {frozen[at:at+45]!r}")
                evidence = "matched stored interval"
            else:
                p = ref["predicted"]
                require(len(rec) == p["lines"] and [r["site"] for r in rec[:-1]] == p["visited"], key)
                require(rec[-2]["settled"] == p["final_available"] and
                        rec[-2]["committed_prefix_after"] == p["paid"], "predicted prefix "+key)
                require(rec[-1]["projection"].get("result") == p["result"] and
                        (rec[-2]["terminal"].get("stop") or {}).get("site") == p["cut_site"], "predicted exit "+key)
                if row["observer"] == "linked-exact":
                    require(rec[-1]["projection"]["available"] == p["selected_available"] and
                            rec[-1]["projection"]["selected_debit"] == p["selected_debit"], key)
                evidence = "matched prediction"
        else:
            require(mode not in modes, "duplicate control")
            modes[mode] = i
            key, evidence = mode, "direct control"
        summary.append(dict(key=key, status=int(status[2]), diagnostic=status[3],
                            rows=len(rec), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), evidence=evidence))
    alias_i = next(i for i,r in enumerate(purchases) if r["label"] == "B3/M1ALIAS/linked-exact")
    alias = streams[alias_i][1]
    def control(mode):
        return streams[modes[mode]][1]
    require(control("early-drop") == alias[:5] and "missing transferred result owner" in
            stats[modes["early-drop"]][3], "specific early result drop under live pool")
    substitutions = {
        "root-first": (5, "return requires the paid body result owner"),
        "root-second": (5, "return requires the paid body result owner"),
        "root-copy": (5, "missing return owner or invalid destination"),
        "callee-first": (5, "missing return owner or invalid destination"),
        "callee-second": (5, "missing return owner or invalid destination"),
        "project-first": (5, "missing transferred result owner at projection"),
        "project-second": (5, "missing transferred result owner at projection"),
        "project-copy": (5, "missing transferred result owner at projection"),
        "body-from-first": (1, "non-body read outside argument list"),
        "body-from-second": (1, "non-body read outside argument list"),
    }
    for mode, (prefix, diagnostic) in substitutions.items():
        i = modes[mode]
        require(stats[i][2:] == ["3", diagnostic] and control(mode) == alias[:prefix],
                f"{mode}: first refusal and exact published prefix")
        if development:
            audit = audits[i]
            moves = [(row[0], row[1]) for row in audit if row[0].startswith("return-to-")]
            expected_moves = []
            if mode.startswith(("root-", "project-")):
                expected_moves.append(("return-to-caller", "5"))
            if mode.startswith("project-"):
                expected_moves.append(("return-to-projection", "5"))
            require(moves == expected_moves, f"{mode}: no move through the refusing boundary")
            require(not any(row[0].startswith("projection-") for row in audit),
                    f"{mode}: no projection access before refusal")
    for mode in ("duplicate", "swap", "copy", "foreign"):
        require(control(mode) == alias[:3] and "paid ticket" in stats[modes[mode]][3], mode)
    require(decoded(case_bytes(results/"foreign-run.jsonl")) == alias[:2], "genuine foreign paid prefix")
    require(len(control("duplicate-cut")) == 3 and
            control("duplicate-cut")[-1]["settled"] == [0,0] and
            "paid ticket" in stats[modes["duplicate-cut"]][3], "validate tickets before refused quote")
    require(control("wrong-slot") == alias[:4] and control("still-borrowed") == alias[:4] and
            control("out-of-order") == alias[:1], "slot, borrow and order controls")
    for mode in ("two-grounds","bad-decimal","bad-subject","literal-mismatch","duplicate-value","dangling",
                 "two-selector-grounds"):
        require(not control(mode) and int(stats[modes[mode]][2]) == 3, mode)
    require(control("missing-c")[0]["report"]["detail"] == "missing-required-grant", "absent C")
    ordinary = control("ordinary-selector")[-1]["projection"]
    require(ordinary["result"] == 5 and "available" not in ordinary and "selected_debit" not in ordinary,
            "ordinary ignores linked selector")
    huge = control("wide-grants")[-1]["projection"]
    require(huge["available"] == [2**96-5,2**127+3] and huge["selected_debit"] == [0,0] and
            huge["result"] == 7, "wide grants / wide unselected visit")
    if development:
        good = audits[alias_i]
        names = [r[0] for r in good]
        require(names.count("frame-publish") == 1 and ["frame-publish","4","-","2"] in good and
                ["return-to-caller","5","v1","4"] in good and ["return-to-projection","5","v1","4"] in good
                and ["projection-witness","4","v1","2"] in good and ["projection-read","5","v1","2"] in good,
                "ALIAS owner transfer and call witness")
        releases = [r[1] for r in good if r[0] == "read-release"]
        require(releases == ["3","2","5"] and names[-1] == "pool-release", "normal owner release order")
        early = audits[modes["early-drop"]]
        require(["read-release","5","v1","1"] in early and
                not any(r[0] == "projection-read" for r in early), "pool alive at early drop")
        failed = audits[modes["allocation"]]
        require(control("allocation") == alias[:3] and control("allocation")[-1]["site"] == "d0.n2" and
                control("allocation")[-1]["settled"] == [2,0], "last permitted publication")
        require(["at-frame-fault","3","1","1","2","0"] in failed and
                ["before-close","3","1","0","2","0"] in failed and
                not any(r[0] in ("frame-publish","projection-read") for r in failed), "Stage and unwind")
        actions = [r[0] for r in failed]
        require(actions.index("injected-frame-failure") < actions.index("cancel-hold") < actions.index("read-release")
                and [r[1] for r in failed if r[0] == "read-release"] == ["3","2"] and
                actions[-1] == "pool-release", "Stage ownership order")
    return summary


if __name__ == "__main__":
    target = Path(sys.argv[3])
    result = check(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[4] == "development")
    with target.open("x",encoding="utf-8",newline="\n") as f:
        json.dump(result,f,indent=2)
        f.write("\n")
    print(f"Verified {len(result)} runtime test selections.")
