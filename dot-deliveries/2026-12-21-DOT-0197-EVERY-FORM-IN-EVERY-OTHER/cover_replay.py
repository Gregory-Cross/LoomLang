"""Selection and exact desk replay of the finite E3 positive pair deck.

Run only after the separately written author evaluator and its pinned-input
replay are sealed. No subprocess, installed evaluator, or network is used.
"""

import argparse
import csv
import hashlib
import json
from pathlib import Path

from cover import candidate_groups, make_packed_offer, outer_after_inner, slot_index, taxonomy
from evaluator import evaluate


PROFILES = ("a3a-pair", "a3b-pair")
PAID_LIMIT = 199
WRAPPER_EVENTS = 2  # entry plus one final packing tuple
FOLDER = Path(__file__).resolve().parent


def line(obj):
    return json.dumps(obj, ensure_ascii=True, separators=(",", ":"), sort_keys=True)


def hash_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replay(offer, observer="linked-exact"):
    return evaluate((line(offer) + "\n").encode("utf-8"), observer)


def put(path, obj):
    path.write_text(line(obj) + "\n", encoding="utf-8", newline="\n")


def put_lines(path, rows):
    path.write_text("".join(line(row) + "\n" for row in rows), encoding="utf-8", newline="\n")


def locate(offer, qualified):
    definition, occurrence = qualified.split(".")
    return definition, occurrence, offer["program"]["definitions"][definition]["sites"][occurrence]


def raw_form(offer, node):
    if node[0] == "call":
        definition = offer["program"]["definitions"][node[1]]
        return "call-ruled" if "rules" in definition else "call-plain"
    if node[0] == "prim":
        return node[1]
    if node[0] == "case_of":
        return "analysis"
    return node[0]


def validate_sites(offer, key, edge, outer, inner, by_paid):
    """Check both concrete identities, source position and relevant payment order."""
    parent_form, role, child_form = key
    pd, po, pnode = locate(offer, edge["outer_site"])
    cd, co, cnode = locate(offer, edge["inner_site"])
    assert raw_form(offer, pnode) == ("call-ruled" if parent_form == "rule" else parent_form)
    assert raw_form(offer, cnode) == child_form
    assert inner["parent"]["reach_index"] == outer["reach_index"]
    assert outer["finished"] and inner["finished"]
    assert edge["outer_visit"] == outer["visit"] and edge["inner_visit"] == inner["visit"]
    assert edge["outer_activation"] == outer["activation"]
    assert edge["inner_activation"] == inner["activation"]
    pid = outer["reach_index"]
    cid = inner["reach_index"]
    assert pid < cid
    assert (cid not in by_paid) == (child_form in ("let", "analysis"))
    if role == "body" and parent_form in ("rule", "call-plain"):
        assert pnode[0] == "call" and pnode[1] == cd
        target = offer["program"]["definitions"][cd]
        if parent_form == "rule":
            # The atlas uses complete all-variable heads. The runtime row names
            # the successful rule and the syntax independently supplies its body.
            rule = target["rules"][edge["slot"]]
            assert all(pattern[0] == "var" for pattern in rule["patterns"])
            assert co == rule["body"]
        else:
            assert co == target["root"]
        assert pd != cd and outer["activation"] != inner["activation"]
        assert by_paid[pid]["ordinal"] <= inner["paid_prefix_before"]
        return
    assert pd == cd and po != co and outer["activation"] == inner["activation"]
    if parent_form == "let":
        child_name = pnode[1 if role == "init" else 2]
    elif parent_form.startswith("call-"):
        child_name = pnode[2][slot_index(role)]
    elif parent_form == "tuple":
        child_name = pnode[1][slot_index(role)]
    elif parent_form == "case":
        child_name = pnode[3]
    elif parent_form == "analysis":
        child_name = pnode[1] if role == "subject" else pnode[4] if role == "else" else pnode[3][edge["slot"]][1]
    elif parent_form in ("add", "sub", "compare"):
        child_name = pnode[2][0 if role == "left" else 1]
    elif parent_form == "get":
        child_name = pnode[1 if role == "tuple" else 2]
    elif parent_form == "length":
        child_name = pnode[1]
    else:
        raise ValueError(key)
    assert co == child_name, (key, edge, cnode, pnode)
    if outer_after_inner(parent_form, role):
        assert by_paid[pid]["ordinal"] > inner["paid_prefix_after"]
    else:
        assert pid not in by_paid


def observed(offer, result, universe):
    """Map admissible, exact representative positions to achieved pairs."""
    assert result["phase"] == "Return", (offer["start"], result.get("phase"), result.get("detail"))
    assert not result["cuts"] and result["terminal"] is None
    by_reach = {r["reach_index"]: r for r in result["reached"]}
    by_paid = {r["reach_index"]: r for r in result["paid"]}
    found = {}
    for pair in result["pairs"]:
        key = (pair["outer"], pair["role"], pair["inner"])
        if key not in universe:
            continue
        slot = slot_index(pair["role"])
        if slot is not None and pair["slot"] != slot:
            continue  # later means the second actual position, not a packing side effect
        inner = by_reach[pair["inner_reach_index"]]
        outer = by_reach[inner["parent"]["reach_index"]]
        validate_sites(offer, key, pair, outer, inner, by_paid)
        found.setdefault(key, []).append(pair)
    return found


def directly_named(triples, found, identities):
    targets = {}
    for identity in identities:
        key = (identity["outer"], identity["slot"], identity["inner"])
        edge = next(
            (edge for edge in found.get(key, [])
             if (edge["outer_site"], edge["inner_site"])
             == (identity["outer_site"], identity["inner_site"])),
            None,
        )
        assert edge is not None, (triples, identity, found.get(key))
        targets.setdefault(key, edge)
    return targets


def candidate_census(profile, universe):
    rows = []
    for i, group in enumerate(candidate_groups(profile), 1):
        offer, ids = make_packed_offer(profile, (group,), start="Q0197-count-%05d" % i)
        result = replay(offer)
        found = observed(offer, result, universe)
        directly_named(group, found, ids)
        cost = len(result["paid"]) - 1  # omit standalone entry
        assert 0 < cost < PAID_LIMIT - WRAPPER_EVENTS
        rows.append((group, frozenset(found), cost))
    return rows


def greedy(candidates, universe):
    unfound = set(universe)
    chosen = []
    while unfound:
        best = None
        gain = 0
        for candidate in candidates:
            group, attained, cost = candidate
            n = len(attained & unfound)
            if n == 0:
                continue
            # Maximise new-class/cost by cross multiplication; deterministic
            # ties prefer more classes, less cost, then lexicographic group.
            outranks = best is None or n * best[2] > gain * cost
            if best is not None and n * best[2] == gain * cost:
                outranks = (-n, cost, group) < (-gain, best[2], best[0])
            if outranks:
                best = candidate
                gain = n
        assert best is not None, sorted(unfound)
        chosen.append(best)
        unfound -= best[1]
    return chosen


def bin_pack(chosen):
    """First fit decreasing by known component payment count."""
    bins = []
    for group, _, cost in sorted(chosen, key=lambda x: (-x[2], x[0])):
        for bucket in bins:
            if bucket[0] + cost <= PAID_LIMIT:
                bucket[0] += cost
                bucket[1].append(group)
                break
        else:
            bins.append([WRAPPER_EVENTS + cost, [group]])
    return bins


def max_call_stack(offer):
    """Bound simultaneous calls along the unfolded, acyclic source tree."""
    defs = offer["program"]["definitions"]

    def depth(definition, stack):
        assert definition not in stack
        callees = [node[1] for node in defs[definition]["sites"].values() if node[0] == "call"]
        return 1 + max((depth(target, (*stack, definition)) for target in callees), default=0)

    def positional(d, site, stack):
        x = defs[d]["sites"][site]
        tag = x[0]
        if tag in ("local", "literal"):
            return 0
        if tag == "call":
            definition = x[1]
            assert definition not in stack
            pending = max(positional(d, a, stack) for a in x[2])
            target = defs[definition]
            roots = [target["root"]] if "root" in target else [r["body"] for r in target["rules"]]
            activate = max(positional(definition, body, (*stack, definition)) for body in roots)
            return 1 + max(pending, activate)
        if tag in ("let", "get", "length"):
            children = x[1:]
        elif tag in ("prim", "case"):
            children = x[2] if tag == "prim" else [x[3]]
        elif tag == "tuple":
            children = x[1]
        elif tag == "case_of":
            children = [x[1]] + [b for _, b in x[3]] + ([x[4]] if x[4] is not None else [])
        else:
            raise ValueError(tag)
        return max((positional(d, child, stack) for child in children), default=0)

    entry = offer["program"]["entry"]
    return depth(entry, ()), positional(entry, defs[entry]["root"], (entry,))


def exact_answer(offer, result):
    return {
        "start": offer["start"], "profile": offer["context"]["descriptors"]["profile"],
        "ordinary": {"phase": result["phase"], "value": result["value"]},
        "linked_exact": {"phase": result["phase"], "value": result["value"], "sample": result["sample"]},
        "result_id": result["result_id"], "available": result["available"],
        "committed_pair": result["committed_pair"], "allocated": result["allocated"],
        "paid": [[r["site"], r["visit"], r["activation"], r["ordinal"], r["row"],
                  r["debit"], r["available"], r["result_id"]] for r in result["paid"]],
        "selected": offer["selection"],
    }


def check_inventory():
    with (FOLDER / "PAIR-TABLE.tsv").open(encoding="utf-8", newline="") as sheet:
        table = list(csv.DictReader(sheet, dialect="excel-tab"))
    for profile in PROFILES:
        target_keys = {
            (row["outer"], row["slot"], row["inner"])
            for row in table if row["profile"] == profile and row["standing"].startswith("allowed")
        }
        assert set(taxonomy(profile)) == target_keys, (profile, target_keys ^ set(taxonomy(profile)))


def run(profile, out, verify):
    universe = set(taxonomy(profile))
    census = candidate_census(profile, universe)
    chosen = greedy(census, universe)
    by_compactness = bin_pack(chosen)
    factor = {}
    result_rows = []
    selection_rows = []
    for i, (predicted_count, groups) in enumerate(by_compactness, 1):
        start = "Q0197-" + profile[:3] + "-deck-%02d" % i
        offer, identities = make_packed_offer(profile, groups, start=start, wrap=True)
        large = replay(offer)
        assert large["phase"] == "Return", (start, large["phase"], large["detail"])
        pair = large["committed_pair"]
        offer["grant"] = dict(zip(("W", "C"), pair))
        exact = replay(offer)
        ordinary = replay(offer, "ordinary")
        assert ordinary == {**exact, "sample": None}, start
        assert exact["value"] == large["value"] and exact["result_id"] == large["result_id"]
        assert exact["available"] == [0, 0] and exact["committed_pair"] == pair
        assert len(exact["paid"]) == predicted_count <= PAID_LIMIT
        assert all((r["row"], r["debit"]) == (s["row"], s["debit"])
                   for r, s in zip(exact["paid"], large["paid"]))
        assert len(exact["attempts"]) == len(exact["paid"])
        def_depth_bound, open_calls_bound = max_call_stack(offer)
        assert max(def_depth_bound, 1 + open_calls_bound) < 64
        found = observed(offer, exact, universe)
        explicit = directly_named(groups, found, identities)
        offer_rel = Path("coverage") / (start + ".offer.json")
        answer_rel = Path("coverage") / (start + ".answer.json")
        for key, incidences in found.items():
            preferred = explicit.get(key, incidences[0])
            priority = 0 if key in explicit else 2 if "-deck-concatenation" in preferred["outer_site"] else 1
            if key in factor and factor[key][0] <= priority:
                continue
            outer, slot, inner = key
            od, oo, _ = locate(offer, preferred["outer_site"])
            id_, io, _ = locate(offer, preferred["inner_site"])
            factor[key] = (priority, {
                "profile": profile, "outer": outer, "slot": slot, "inner": inner,
                "outer_form": "call-ruled" if outer == "rule" else outer,
                "inner_form": inner, "offer": offer_rel.as_posix(), "start": start,
                "selection": offer["selection"],
                "outer_site": preferred["outer_site"], "inner_site": preferred["inner_site"],
                "outer_definition": od, "outer_occurrence": oo,
                "inner_definition": id_, "inner_occurrence": io,
                "outer_visit": preferred["outer_visit"], "inner_visit": preferred["inner_visit"],
                "outer_activation": preferred["outer_activation"], "inner_activation": preferred["inner_activation"],
                "outer_priced_after_inner": outer_after_inner(outer, slot),
                "inner_is_priced": inner not in ("let", "analysis"),
                "slot_index": preferred["slot"],
                "witness_kind": ("target", "incidental", "packing-tuple")[priority],
            })
        items = [(out / offer_rel.name, offer), (out / answer_rel.name, exact_answer(offer, exact))]
        for path, obj in items:
            if verify:
                assert path.read_text(encoding="utf-8") == line(obj) + "\n", path
            else:
                put(path, obj)
        selection_rows.append((start, groups))
        result_rows.append({
            "start": start, "paid": predicted_count, "work": pair[0], "construction": pair[1],
            "unique_pairs": len(found), "named_targets": len(explicit), "components": len(groups),
            "definitions": len(offer["program"]["definitions"]),
            "def_depth_upper_bound": def_depth_bound,
            "open_calls_upper_bound_excluding_entry": open_calls_bound,
            "offer": offer_rel.as_posix(), "answer": answer_rel.as_posix(),
        })
    assert set(factor) == universe, sorted(universe - factor.keys())
    print(profile, "covered", len(factor), "/", len(universe),
          "candidates", len(census), "selected components", len(chosen),
          "packed offers", len(result_rows), "paid", sum(row["paid"] for row in result_rows))
    return [factor[key][1] for key in sorted(factor)], result_rows, selection_rows, {
        "profile": profile, "required_pairs": len(universe), "covered_pairs": len(factor),
        "candidate_components": len(census), "chosen_components": len(chosen),
        "packed_offers": len(result_rows),
        "paid_steps": sum(row["paid"] for row in result_rows),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--evaluator-sha256", required=True, help="author's pre-candidate evaluator hash")
    args = parser.parse_args()
    actual = hash_file(FOLDER / "evaluator.py")
    assert actual == args.evaluator_sha256, ("author evaluator changed", actual)
    check_inventory()
    out = FOLDER / "coverage"
    out.mkdir(exist_ok=True)
    index, offers, selection, aggregate = [], [], [], []
    for profile in PROFILES:
        i, o, s, a = run(profile, out, args.verify)
        index.extend(i)
        offers.extend(o)
        selection.extend(s)
        aggregate.append(a)
    for profile in PROFILES:
        rows = [row for row in index if row["profile"] == profile]
        index_file = out / ("COVER-INDEX-" + profile[:3] + ".jsonl")
        if args.verify:
            assert index_file.read_text(encoding="utf-8") == "".join(line(row) + "\n" for row in rows)
        else:
            put_lines(index_file, rows)
    summary = {
        "author_evaluator_sha256": actual,
        "generator_sha256": hash_file(FOLDER / "cover.py"),
        "coverage_replay_sha256": hash_file(FOLDER / "cover_replay.py"),
        "profiles": aggregate, "offers": offers, "selection": selection,
    }
    if args.verify:
        assert (out / "COVER-SUMMARY.json").read_text(encoding="utf-8") == line(summary) + "\n"
    else:
        put(out / "COVER-SUMMARY.json", summary)


if __name__ == "__main__":
    main()
