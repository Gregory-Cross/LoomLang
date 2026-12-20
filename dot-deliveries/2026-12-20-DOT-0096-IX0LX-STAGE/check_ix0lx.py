#!/usr/bin/env python3
"""IX0Lx: a bounded, standalone source-to-synthetic evidence check.

No compiler imports/launches, frozen streams, receipts or external dependencies.
The healthy synthetic bytes are not a surrogate for any historical recording.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path

CONTROL = "IX0Lx"
VARIANT = "IX0Lx/IX0L"
OBSERVERS = {"ordinary": 56, "linked-exact": 57}
SITE = "d0.n0"
VISIT = 1
INDEX, FRAGMENT = 6, 5
PHASE = "Stage"
PHASE_LABEL = "second Sub d0.n0 Stage / formed 2 miss instead of formed 1 hit"
PIN = "928720a550f0a51cc93b88a417163b16562f5a94"
MAX_INPUT = 65536
MAX_WITNESS = 262144
MAX_RECORDS = 16
MAX_FRAGMENTS = 12
DIGITS = "0123456789abcdef"
SOURCE_DIGESTS = {
    "OPEN-ITEM.md": "6dd02d0e167de95d2534a2247dbdbd729f95121342b3bd5f02785bde6e9fad0a",
    "IX0L.json": "9b55bc04e9856efa9e56f5a94070597430bbe2b62f1216eae271bcbc7874f30d",
    "FIRST-DIFFERENCE-R1.json": "2e2afcdf0714ea6a96a72c63345d57c86c427c779cc979928d1687c295ee978d",
    "call_twins.py": "09a82a7caa0aff8104c30d556fda67d579c2f373ab805ab4950d82112634adad",
    "a1_runtime.c": "1a87922274d750a49d6656aeee5b0731724739e137da8a1dee5820fbf61b94aa",
    "a1_compare.py": "a5abcb695accb5b2fb572d167c256b466272b2d0e619bd69933f36c04b89acbb",
    "a1_emit.py": "1ccec24e65d4abb0526a8de397d1f929039580eca2f97acc455660460418b4c1",
}

# The named unchanged envelope, with both value and presence checked. This is
# deliberately not a schema for the whole historical line.
EARLIER = (
    "activation", "balances_before", "batch", "committed_prefix_before",
    "definition", "event", "initial", "kind", "observer", "occurrence",
    "pending_arguments", "pending_primitives", "reading", "request_prefix",
    "source", "start", "start_context", "trail_prefix",
)

# Independent expected verdicts, set before executing the finite matrix.
PREDICTIONS = {
    "positive": ("accept", "accept", False),
    "changed-prefix": ("prefix-bytes", "not-reached", None),
    "swapped-observer-binding": ("binding", "not-reached", None),
    "wrong-site": ("site", "not-reached", None),
    "boolean-visit": ("visit", "not-reached", None),
    "changed-earlier-fragment": ("earlier-fragments", "not-reached", None),
    "old-formed-ordinal": ("stage", "not-reached", None),
    "wrong-interned-flag": ("stage", "not-reached", None),
    "unchanged-stage": ("stage", "not-reached", None),
    "missing-line-feed": ("accept", "framing", None),
    "later-only-instead-of-stage": ("stage", "not-reached", None),
    "extra-late-change-after-correct-stage": ("accept", "accept", True),
    "extra-record": ("accept", "framing", None),
    "noncanonical-target": ("canonical-target", "not-reached", None),
    "earlier-field-presence": ("earlier:pending_arguments", "not-reached", None),
    "prefix-binding-only": ("prefix-digest", "not-reached", None),
    "extra-stage-field": ("stage", "not-reached", None),
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    """UTF-8, sorted keys, no added spaces, one LF; independent implementation."""
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8") + b"\n"


def distinct_keys(pairs):
    result = {}
    for key, value in pairs:
        check(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def reject_constant(token):
    raise ValueError("non-finite JSON constant: " + token)


def parse(data, limit=MAX_INPUT):
    check(len(data) <= limit, "CAPPED input bytes")
    return json.loads(data.decode("utf-8"), object_pairs_hook=distinct_keys,
                      parse_constant=reject_constant)


def read_bounded(path, limit):
    with path.open("rb") as f:
        data = f.read(limit + 1)
    check(len(data) <= limit, "CAPPED file bytes")
    return data


def sources(folder):
    material = {}
    for name, digest in SOURCE_DIGESTS.items():
        material[name] = read_bounded(folder / name, MAX_INPUT)
        check(sha(material[name]) == digest, "source digest: " + name)
    return material


def derive(start_bytes):
    """One narrowly qualified hand-derived owner/key model, not a Loom evaluator."""
    d = parse(start_bytes)
    check(d["start"] == "IX0L" and d["batch"] == "B13"
          and d["reading"] == "metered" and d["selection"] == ["d0", "n0", 1]
          and d["context"]["descriptors"]["profile"] == "b13-pair"
          and d["grant"] == {"W": 79, "C": 2}, "start scope")
    check(d["offered"] == ["h0"] and d["admissions"] == {"h0": "v0"}
          and d["pool"] == {"v0": 5}, "one admitted pool value")
    value = d["pool"][d["admissions"][d["offered"][0]]]
    entry = d["program"]["entry"]
    definition = d["program"]["definitions"][entry]
    q = definition["sites"]
    root = definition["root"]
    check(entry == "d0" and definition["parameters"] == ["p0"]
          and root == "n0" and q[root] == ["prim", "sub", ["n1", "n6"]], "outer Sub")
    left_let, right_local = q[root][2]
    kind, inner, let_body = q[left_let]
    check(kind == "let" and q[inner] == ["prim", "sub", ["n3", "n4"]]
          and let_body == "n5", "inner Sub/let")
    sub_l, sub_r = q[inner][2]
    check(set(q) == {root, left_let, right_local, inner, let_body, sub_l, sub_r}
          and all(q[n] == ["local", "d0.p0"]
                  for n in (sub_l, sub_r, let_body, right_local)), "no read of the bound zero")

    def label(site):
        return entry + "." + site

    def mode(forget_on_last_owner):
        catalogue = {value: "v0"}
        formed = 0

        def stage_sub(left, right):
            result = max(0, left - right)
            if result in catalogue:
                return result, {"phase": PHASE, "reference": catalogue[result], "interned": True}
            return result, {"phase": PHASE, "reference": ["formed", formed + 1], "interned": False}

        zero, first = stage_sub(value, value)
        check(zero == 0 and first == {"phase": PHASE, "reference": ["formed", 1], "interned": False},
              "first Sub must miss")
        # Conditional on a successful inner commit. p0 and its local reads own
        # 5, not 0. The fresh zero's one owner moves into the local let holder.
        catalogue[zero] = first["reference"]
        formed = first["reference"][1]
        body_value = value
        # Conditional on O7 releasing the last zero owner after body result and
        # before n6, no extra zero ownership. Healthy releases the block while
        # retaining the copied-digit key. IX0C conditionally retires the key.
        if forget_on_last_owner:
            del catalogue[zero]
        outer, second = stage_sub(body_value, value)
        check(outer == 0, "outer numeric result")
        return {
            "first_sub_stage": first, "first_sub_result": zero,
            "before_second": {"zero_key_present": zero in catalogue,
                              "formed_counter": formed, "zero_block_live": False},
            "outer_sub_stage": second, "outer_sub_result": outer,
        }

    return {
        "claim": "INFERENCE; successful entry/staging and named O7 wiring premises",
        "start_sha256": sha(start_bytes), "selected": [entry, root, 1],
        "n0_operands": [value, value], "n2_operands": [value, value],
        "event_order_under_premises": [
            label("entry"), label(sub_l), label(sub_r), label(inner),
            label(let_body), label(right_local), label(root),
        ],
        "ownership_transition": {
            "result": "fresh zero", "owners_at_inner_commit": 1,
            "holder_sequence": ["inner result", "let binding", "released by O7"],
            "release_after": label(let_body), "release_before": label(right_local),
            "compiler_generation_replayed": False,
        },
        "healthy": mode(False), "plant": mode(True),
    }


def table_join(table_bytes, facts):
    table = parse(table_bytes)
    check(table["format"] == "FD-1-R1" and isinstance(table["rows"], list)
          and len(table["rows"]) <= MAX_RECORDS, "CAPPED or wrong table")
    wanted = []
    for observer, index in OBSERVERS.items():
        hits = [r for r in table["rows"] if
                (r.get("control"), r.get("variant"), r.get("observer")) == (CONTROL, VARIANT, observer)]
        check(len(hits) == 1, "missing or duplicate historical binding: " + observer)
        row = hits[0]
        fields = {
            "table_index": index, "index": INDEX, "fragment": FRAGMENT,
            "site": SITE, "visit": VISIT, "phase": PHASE, "field": "reference",
            "old": facts["healthy"]["outer_sub_stage"]["reference"],
            "new": facts["plant"]["outer_sub_stage"]["reference"],
            "first_detector_phase": PHASE_LABEL, "status": "DERIVED",
        }
        for key, value in fields.items():
            check(canonical(row[key]) == canonical(value), "historical " + key)
        check(is_digest(row["prefix"]), "historical digest syntax")
        wanted.append({"claim": "SOURCE; DERIVED row, prefix bytes not replayed",
                       "control": CONTROL, "variant": VARIANT, "observer": observer,
                       **fields, "prefix_sha256": row["prefix"]})
    check(sum(r.get("control") == CONTROL for r in table["rows"]) == len(wanted),
          "extra IX0Lx row")
    check(len({r["prefix_sha256"] for r in wanted}) == 2, "observer prefixes not distinct")
    return wanted


def is_digest(s):
    return isinstance(s, str) and len(s) == 64 and all(c in DIGITS for c in s)


def records(blob):
    check(len(blob) <= MAX_INPUT, "CAPPED stream bytes")
    parts = blob.split(b"\n")
    check(len(parts) - 1 + bool(parts[-1]) <= MAX_RECORDS, "CAPPED record count")
    return [part + b"\n" for part in parts[:-1]] + ([parts[-1]] if parts[-1] else [])


def record_object(line):
    obj = parse(line)
    check(isinstance(obj, dict) and canonical(obj) == line, "canonical record")
    return obj


def plan_binding(spec, observer):
    wanted = {"domain": "SYNTHETIC", "control": CONTROL, "variant": VARIANT,
              "observer": observer, "index": INDEX, "fragment": FRAGMENT}
    return (observer in OBSERVERS and
            all(key in spec and canonical(spec[key]) == canonical(value)
                for key, value in wanted.items()) and is_digest(spec.get("prefix_sha256")))


def stage_at_first_difference(observer, spec, healthy, candidate, old_stage, new_stage):
    """Observe up to and through Stage, not the rest of the event/stream."""
    if not plan_binding(spec, observer):
        return "binding"
    before, after = records(healthy), records(candidate)
    if len(before) <= INDEX or len(after) < INDEX or before[:INDEX] != after[:INDEX]:
        return "prefix-bytes"
    if sha(b"".join(after[:INDEX])) != spec["prefix_sha256"]:
        return "prefix-digest"
    if len(after) == INDEX:
        return "missing-event"
    baseline = record_object(before[INDEX])
    try:
        current = record_object(after[INDEX])
    except (ValueError, UnicodeError, OverflowError, RecursionError):
        return "canonical-target"
    if current.get("site") != SITE or baseline.get("site") != SITE:
        return "site"
    if any(type(r.get("visit")) is not int or r["visit"] != VISIT for r in (baseline, current)):
        return "visit"
    if baseline.get("observer") != observer:
        return "binding"
    for field in EARLIER:
        if ((field in baseline) != (field in current)
                or canonical(baseline.get(field)) != canonical(current.get(field))):
            return "earlier:" + field
    f0, f1 = baseline.get("fragments"), current.get("fragments")
    if not all(isinstance(f, list) and FRAGMENT < len(f) <= MAX_FRAGMENTS for f in (f0, f1)):
        return "fragment-shape"
    if canonical(f0[:FRAGMENT]) != canonical(f1[:FRAGMENT]):
        return "earlier-fragments"
    if not isinstance(f0[FRAGMENT], dict) or any(
            k not in f0[FRAGMENT] or canonical(f0[FRAGMENT][k]) != canonical(v)
            for k, v in old_stage.items()):
        return "healthy-stage-binding"
    target = {**f0[FRAGMENT], **new_stage}
    if canonical(target) != canonical(f1[FRAGMENT]):
        return "stage"
    return "accept"


def framing(healthy, candidate):
    return (candidate.endswith(b"\n") and candidate.count(b"\n") == healthy.count(b"\n"))


def first_raw_diff(expected, actual):
    """Where two synthetic byte strings first differ (None for equality)."""
    for i, (x, y) in enumerate(zip(expected, actual)):
        if x != y:
            break
    else:
        if len(expected) == len(actual):
            return None
        i = min(len(expected), len(actual))
    return {"byte_0_based": i, "record_0_based": expected[:i].count(b"\n"),
            "expected_octet": expected[i] if i < len(expected) else None,
            "actual_octet": actual[i] if i < len(actual) else None}


def synthetic_fixture(observer, facts):
    old = facts["healthy"]["outer_sub_stage"]
    new = facts["plant"]["outer_sub_stage"]
    sites = facts["event_order_under_premises"]
    # Each preceding record is a made-up marker, not native trace structure.
    prefix_lines = [
        canonical({"synthetic": True, "ordinal": i, "observer": observer, "site_hint": site})
        for i, site in enumerate(sites[:INDEX])
    ]
    # The extra field inside Stage checks that a correct old/new pair does not
    # permit changes elsewhere within Stage. Post-Stage sentinel has no authority.
    first_fragments = [{"synthetic_fragment": i} for i in range(FRAGMENT)]
    body = {"start": "IX0L", "batch": "B13", "reading": "metered", "event": "sub",
            "kind": "synthetic-event", "observer": observer, "activation": 1,
            "site": SITE, "visit": VISIT, "definition": "d0", "occurrence": "n0",
            "fragments": [*first_fragments, {"synthetic_marker": "A", **old},
                          {"synthetic_post_stage": "A"}]}
    altered = copy.deepcopy(body)
    altered["fragments"][FRAGMENT].update(new)
    tail = canonical({"observer": observer, "opaque_tail": "A", "synthetic": True})
    prefix = b"".join(prefix_lines)
    return (
        {"domain": "SYNTHETIC", "control": CONTROL, "variant": VARIANT, "observer": observer,
         "index": INDEX, "fragment": FRAGMENT, "prefix_sha256": sha(prefix)},
        prefix + canonical(body) + tail,
        prefix + canonical(altered) + tail,
    )


def mutation(case, plan, healthy, intended, alternate):
    """One explicit change from the positive witness, except the named composite."""
    plan = copy.deepcopy(plan)
    if case == "positive":
        return plan, intended
    if case == "swapped-observer-binding":
        return alternate, intended
    if case == "prefix-binding-only":
        plan["prefix_sha256"] = sha(b"SYNTHETIC negative prefix binding")
        return plan, intended
    if case == "missing-line-feed":
        return plan, intended[:-1]
    if case == "extra-record":
        return plan, intended + canonical({"synthetic_extra": "A"})
    lines = records(intended)
    if case == "changed-prefix":
        r = record_object(lines[0])
        r["ordinal"] = 9
        lines[0] = canonical(r)
    elif case == "extra-late-change-after-correct-stage":
        tail = record_object(lines[-1])
        tail["opaque_tail"] = "B"
        lines[-1] = canonical(tail)
    elif case == "noncanonical-target":
        lines[INDEX] = b" " + lines[INDEX]
    else:
        r = record_object(lines[INDEX])
        stage = r["fragments"][FRAGMENT]
        baseline = record_object(records(healthy)[INDEX])
        if case == "wrong-site":
            r["site"] = "d0.n2"
        elif case == "boolean-visit":
            r["visit"] = True
        elif case == "changed-earlier-fragment":
            r["fragments"][FRAGMENT - 1]["synthetic_fragment"] = 9
        elif case == "old-formed-ordinal":
            stage["reference"] = baseline["fragments"][FRAGMENT]["reference"]
        elif case == "wrong-interned-flag":
            stage["interned"] = True
        elif case == "unchanged-stage":
            r["fragments"][FRAGMENT] = baseline["fragments"][FRAGMENT]
        elif case == "later-only-instead-of-stage":
            r["fragments"][FRAGMENT] = baseline["fragments"][FRAGMENT]
            r["fragments"][FRAGMENT + 1]["synthetic_post_stage"] = "B"
        elif case == "earlier-field-presence":
            r["pending_arguments"] = None   # missing and present-null are different
        elif case == "extra-stage-field":
            stage["spurious"] = 0
        else:
            raise ValueError("unknown mutation")
        lines[INDEX] = canonical(r)
    return plan, b"".join(lines)


def evaluate(observer, spec, healthy, candidate, intended, facts):
    first = stage_at_first_difference(observer, spec, healthy, candidate,
                                      facts["healthy"]["outer_sub_stage"],
                                      facts["plant"]["outer_sub_stage"])
    frame = "not-reached" if first != "accept" else "accept" if framing(healthy, candidate) else "framing"
    # A diagnostic for the synthetic fixture only, not an extension of the claim.
    unbound_drift = candidate != intended if frame == "accept" else None
    return first, frame, unbound_drift


def synthetic_run(facts):
    fixtures = {obs: synthetic_fixture(obs, facts) for obs in OBSERVERS}
    output = []
    check(len(PREDICTIONS) - 1 <= 16, "CAPPED mutation count")
    for observer in OBSERVERS:
        plan, healthy, intended = fixtures[observer]
        alternate = next(fixtures[x][0] for x in OBSERVERS if x != observer)
        verdicts = []
        for case, expected in PREDICTIONS.items():
            spec, candidate = mutation(case, plan, healthy, intended, alternate)
            actual = evaluate(observer, spec, healthy, candidate, intended, facts)
            check(actual == expected, f"{observer}/{case}: {actual!r} instead of {expected!r}")
            if case == "extra-late-change-after-correct-stage":
                check(len(candidate) == len(intended), "late control should preserve byte count")
                check(first_raw_diff(intended, candidate)["record_0_based"] > INDEX,
                      "late drift must be after the event line")
            verdicts.append({"case": case, "expected": expected, "actual": actual,
                             "candidate_sha256": sha(candidate),
                             "candidate_bytes": len(candidate),
                             "first_raw_diff_from_healthy": first_raw_diff(healthy, candidate),
                             "first_raw_diff_from_intended": first_raw_diff(intended, candidate)})
        output.append({"observer": observer, "plan": plan,
                       "healthy_utf8_lf": healthy.decode("utf-8"),
                       "intended_plant_utf8_lf": intended.decode("utf-8"),
                       "results": verdicts})
    return output


def main():
    p = argparse.ArgumentParser()
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--sources", type=Path)
    mode.add_argument("--replay", type=Path)
    p.add_argument("--write", type=Path)
    opt = p.parse_args()
    if opt.sources:
        check(opt.write is not None, "source run requires --write")
        material = sources(opt.sources)
        facts = derive(material["IX0L.json"])
        results = synthetic_run(facts)
        history = table_join(material["FIRST-DIFFERENCE-R1.json"], facts)
        check(not ({r["prefix_sha256"] for r in history}
                   & {r["plan"]["prefix_sha256"] for r in results}),
              "synthetic and historical hash domains mixed")
        artifact = {
            "format": "DOT-0096-IX0LX-WITNESS-1", "source_pin": PIN,
            "derivation": facts, "historical_derivative_only": history,
            "unknown_historical": ["exact preceding bytes", "exact Stage/envelope surrounding bytes",
                                   "terminal and suffix", "compiler-generated release wiring"],
            "held_equal_earlier_envelope": EARLIER,
            "status_tuple": ["first_stage", "stream_framing", "synthetic_late_drift_outside_claim"],
            "synthetic": results,
        }
        opt.write.write_bytes(canonical(artifact))
    else:
        check(opt.write is None, "no write during replay")
        artifact = parse(read_bounded(opt.replay, MAX_WITNESS), MAX_WITNESS)
        check(artifact["source_pin"] == PIN
              and artifact["format"] == "DOT-0096-IX0LX-WITNESS-1", "replay format")
        results = synthetic_run(artifact["derivation"])
        check(canonical(results) == canonical(artifact["synthetic"]), "synthetic replay mismatch")
        history = artifact["historical_derivative_only"]
        print("Historical metadata is informational only in replay-only mode.")
    for row in history:
        print("DERIVED", row["observer"], "table_index=" + str(row["table_index"]),
              "index=" + str(row["index"]), "fragment=" + str(row["fragment"]),
              "historical_prefix_sha256=" + row["prefix_sha256"])
    for row in results:
        print("SYNTHETIC", row["observer"], "prefix_sha256=" + row["plan"]["prefix_sha256"])
        for case in row["results"]:
            print(case["case"], *case["actual"])
    print("PASS: 2 positive, 32 bounded mutations; no native or historical byte replay.")


if __name__ == "__main__":
    main()
