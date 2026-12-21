#!/usr/bin/env python3
"""Bounded standalone reader grammar evidence, not a compiler or fixture runner."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import resource


LABEL_LIMIT = 2400
TOKEN_LIMIT = 64
BYTE_LIMIT = 256
STEP_LIMIT = 256
MEMORY_LIMIT = 1024**3
ALPHABET = ("def", "x", "7", "[", "]", ",", "=")
SEEDS = {
    "S1": "def f [ ] = a [ ]",
    "S2": "def f [ x , y ] = a [ x , b [ ] , c [ 7 , y ] ]",
    "S3": "def f [ x ] = a [ b [ c [ x ] ] , d [ 0 ] ] def g [ z ] = z",
}
MUTANTS = (
    "trailing_parameter_comma",
    "trailing_argument_comma",
    "omit_empty_apply",
    "reverse_children",
    "greedy_close",
    "premature_eof",
    "wrong_expected",
    "wrong_token_start",
    "drop_enclosing_list",
    "reverse_parameters",
    "reverse_declarations",
)
DESCRIPTOR_SHA = "c2eb504de3a307ff8e9c986650c8eb6cb413dc2fa517660b0a9b7619f224c28d"


class Capped(Exception):
    pass


def bounded_shape(source, token_count):
    if len(source.encode("ascii")) > BYTE_LIMIT or token_count > TOKEN_LIMIT:
        raise Capped("source byte or lexical token bound")


# Lane A: grammar-driven recursive descent. Each expression returns a
# completed tree to its recursive caller. Its input is single-space chunks.
def recursive(source):
    chunks = source.split(" ") if source else []
    bounded_shape(source, len(chunks))
    cursor = 0
    offsets = []
    for chunk in chunks:
        if not re.fullmatch(r"(?:[A-Za-z_][A-Za-z0-9_]*|0|[1-9][0-9]*|[\[\],=])", chunk):
            raise ValueError(f"out of normalized lexical domain: {chunk!r}")
        offsets.append(cursor)
        cursor += len(chunk) + 1
    offsets.append(len(source))
    idx, steps = 0, 0
    events = []

    class Refusal(Exception):
        pass

    def step():
        nonlocal steps
        if steps == STEP_LIMIT:
            raise Capped("recursive grammar transitions")
        steps += 1

    def peek():
        return chunks[idx] if idx < len(chunks) else None

    def wordlike(spelling):
        return spelling is not None and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", spelling)

    def consume():
        nonlocal idx
        step()
        spelling, start = chunks[idx], offsets[idx]
        idx += 1
        return spelling, [start, start + len(spelling)]

    def fail(site, expected):
        token = peek()
        actual = {"kind": "End_of_source"} if token is None else {"kind": "Token", "spelling": token}
        raise Refusal(site, {"status": "REFUSED", "code": "read.syntax", "expected": expected,
                             "actual": actual, "at": {"source_offset": offsets[idx]}})

    def need(site, spelling):
        step()
        if peek() != spelling:
            fail(site, spelling)
        return consume()

    def name(site, expected):
        step()
        if not wordlike(peek()):
            fail(site, expected)
        raw, span = consume()
        return {"spelling": raw, "span": span}

    def expression(site, expected):
        step()
        spelling = peek()
        if spelling is not None and spelling[0].isdigit():
            digits, span = consume()
            return {"form": "Literal", "digits": digits, "span": span}
        if not wordlike(spelling):
            fail(site, expected)
        head, span = consume()
        head = {"spelling": head, "span": span}
        if peek() != "[":
            return {"form": "Reference", "word": head, "span": span}
        consume()
        args = []
        if peek() == "]":
            events.append({"edge": "empty_apply", "byte": offsets[idx]})
        else:
            args.append(expression("argument_first", "expression or ]"))
            while peek() == ",":
                step()
                consume()
                args.append(expression("argument_after_comma", "expression"))
            if peek() != "]":
                fail("argument_separator", ", or ]")
        _, close = consume()
        return {"form": "Apply", "head": head, "arguments": args, "span": [span[0], close[1]]}

    def definition():
        _, start = need("top", "def")
        head = name("name", "word")
        need("parameter_open", "[")
        params = []
        if peek() == "]":
            events.append({"edge": "empty_parameters", "byte": offsets[idx]})
        else:
            params.append(name("parameter_first", "word or ]"))
            while peek() == ",":
                step()
                consume()
                params.append(name("parameter_after_comma", "word"))
            if peek() != "]":
                fail("parameter_separator", ", or ]")
        consume()
        need("equals", "=")
        body = expression("body", "expression")
        return {"name": head, "parameters": params, "body": body,
                "span": [start[0], body["span"][1]]}

    defs = []
    try:
        while peek() is not None:
            step()
            if defs and peek() == "def":
                events.append({"edge": "declaration_boundary", "byte": offsets[idx]})
            defs.append(definition())
        step()
    except Refusal as ex:
        site, result = ex.args
        return {"result": result, "refusal_site": site, "edges": events,
                "completed_definitions": len(defs), "transitions": steps}
    return {"result": {"status": "READ", "definitions": defs, "eof_byte": len(source)},
            "refusal_site": None, "edges": events, "completed_definitions": len(defs),
            "transitions": steps}


# Lane B: independent byte scanner and explicit pending-application machine.
# A completed argument is delivered to exactly the top frame. CLOSE reduces
# one frame; it does not read a sibling delimiter on the enclosing frame's behalf.
def scan_bytes(source):
    raw = source.encode("ascii")
    if len(raw) > BYTE_LIMIT:
        raise Capped("byte scanner source bound")
    size, pos = len(raw), 0
    tokens = []

    def letter(b):
        return 65 <= b <= 90 or 97 <= b <= 122 or b == 95

    while pos < size:
        start = pos
        b = raw[pos]
        pos += 1
        if b == 32:
            continue
        if letter(b):
            kind = "word"
            while pos < size and (letter(raw[pos]) or 48 <= raw[pos] <= 57):
                pos += 1
        elif 48 <= b <= 57:
            kind = "digits"
            while pos < size and 48 <= raw[pos] <= 57:
                pos += 1
            if b == 48 and pos != start + 1:
                raise ValueError("not a canonical natural")
        elif b in b"[],=":
            kind = chr(b)
        else:
            raise ValueError("outside ASCII census")
        if len(tokens) == TOKEN_LIMIT:
            raise Capped("byte scanner token bound")
        tokens.append((kind, raw[start:pos].decode("ascii"), start, pos))
    return tokens


def pending(source, mutation=None):
    tokens = scan_bytes(source)
    end = len(source.encode("ascii"))
    if mutation == "premature_eof":
        # Off by one in the lookahead frontier: the last token is never seen.
        tokens = tokens[:-1]
    eof = ("eof", None, end, end)
    i, steps = 0, 0
    defs, frames, events = [], [], []
    state = "top"

    def step():
        nonlocal steps
        if steps == STEP_LIMIT:
            raise Capped("pending-application transitions")
        steps += 1

    def bad(expected, token):
        kind, spelling, lo, hi = token
        if mutation == "wrong_expected" and expected == ", or ]":
            expected = "]"
        if mutation == "wrong_token_start" and kind != "eof":
            lo = hi
        actual = {"kind": "End_of_source"}
        if kind != "eof":
            actual = {"kind": "Token", "spelling": spelling}
        return {"result": {"status": "REFUSED", "code": "read.syntax", "expected": expected,
                           "actual": actual, "at": {"source_offset": lo}},
                "refusal_site": state, "edges": events, "completed_definitions": len(defs),
                "transitions": steps}

    def close_frame(hi):
        nonlocal i
        head, args = frames.pop()
        i += 1
        if mutation == "greedy_close" and i < len(tokens) and tokens[i][0] == "]":
            step()
            i += 1
        if mutation == "drop_enclosing_list" and frames:
            frames.clear()
        if mutation == "omit_empty_apply" and not args:
            return {"form": "Reference", "word": head, "span": head["span"]}
        if mutation == "reverse_children":
            args.reverse()
        return {"form": "Apply", "head": head, "arguments": args, "span": [head["span"][0], hi]}

    while True:
        step()
        token = tokens[i] if i < len(tokens) else eof
        tk, raw, lo, hi = token
        if state == "top":
            if tk == "eof":
                ordered = defs if mutation != "reverse_declarations" else list(reversed(defs))
                return {"result": {"status": "READ", "definitions": ordered, "eof_byte": end},
                        "refusal_site": None, "edges": events, "completed_definitions": len(defs),
                        "transitions": steps}
            if tk != "word" or raw != "def":
                return bad("def", token)
            if defs:
                events.append({"byte": lo, "edge": "declaration_boundary"})
            decl_begin, params = lo, []
            i += 1
            state = "name"
        elif state == "name":
            if tk != "word":
                return bad("word", token)
            decl_name = {"span": [lo, hi], "spelling": raw}
            i += 1
            state = "parameter_open"
        elif state == "parameter_open":
            if tk != "[":
                return bad("[", token)
            i += 1
            state = "parameter_first"
        elif state in ("parameter_first", "parameter_after_comma"):
            first = state == "parameter_first"
            if tk == "]" and (first or mutation == "trailing_parameter_comma"):
                if first:
                    events.append({"byte": lo, "edge": "empty_parameters"})
                state = "equals"
            elif tk == "word":
                params.append({"span": [lo, hi], "spelling": raw})
                state = "parameter_separator"
            else:
                return bad("word or ]" if first else "word", token)
            i += 1
        elif state == "parameter_separator":
            if tk == ",":
                state = "parameter_after_comma"
            elif tk == "]":
                state = "equals"
            else:
                return bad(", or ]", token)
            i += 1
        elif state == "equals":
            if tk != "=":
                return bad("=", token)
            i += 1
            state = "body"
        elif state in ("body", "argument_first", "argument_after_comma"):
            first = state == "argument_first"
            if tk == "]" and (first or (state == "argument_after_comma" and
                                       mutation == "trailing_argument_comma")):
                if first:
                    events.append({"byte": lo, "edge": "empty_apply"})
                node = close_frame(hi)
                state = "deliver"
            elif tk == "word":
                head = {"span": [lo, hi], "spelling": raw}
                i += 1
                state = "head"
            elif tk == "digits":
                node = {"span": [lo, hi], "digits": raw, "form": "Literal"}
                i += 1
                state = "deliver"
            else:
                return bad("expression or ]" if first else "expression", token)
        elif state == "head":
            if tk == "[":
                frames.append((head, []))
                i += 1
                state = "argument_first"
            else:
                node = {"span": head["span"], "word": head, "form": "Reference"}
                state = "deliver"
        elif state == "deliver":
            if frames:
                frames[-1][1].append(node)
                state = "argument_separator"
            else:
                ordered = params if mutation != "reverse_parameters" else list(reversed(params))
                defs.append({"body": node, "span": [decl_begin, node["span"][1]],
                             "parameters": ordered, "name": decl_name})
                state = "top"
        elif state == "argument_separator":
            if tk == ",":
                i += 1
                state = "argument_after_comma"
            elif tk == "]":
                node = close_frame(hi)
                state = "deliver"
            else:
                return bad(", or ]", token)
        else:
            raise AssertionError(state)


def write_json(path, obj):
    Path(path).write_bytes((json.dumps(obj, sort_keys=True, ensure_ascii=True, indent=2) + "\n").encode("utf-8"))


def write_jsonl(path, objects):
    with Path(path).open("wb") as out:
        for obj in objects:
            out.write((json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(",", ":")) + "\n").encode("utf-8"))


def file_bytes(path, size_bound):
    with Path(path).open("rb") as f:
        value = f.read(size_bound + 1)
    if len(value) > size_bound:
        raise Capped(f"artifact bound for {Path(path).name}")
    return value


def inventory(path):
    raw = file_bytes(path, 65536)
    if sha256(raw).hexdigest() != DESCRIPTOR_SHA:
        raise SystemExit("STOP: descriptor digest mismatch")
    all_lines = raw.splitlines()
    if len(all_lines) > 256:
        raise Capped("descriptor bound")
    rows = []
    for lineno, line in enumerate(all_lines, 1):
        d = json.loads(line)
        expected = d["expect"].split("|", 1)[0].split("@", 1)[0]
        if expected in ("ok", "eof") or expected.startswith("depth="):
            family = "advertised_success"
        elif expected.startswith("read."):
            family = expected
        elif expected.startswith("tool."):
            family = expected
        else:
            raise ValueError(expected)
        rows.append({"line": lineno, "id": d["id"], "entry": d.get("entry", "unspecified"),
                     "view": d.get("view", "unspecified"),
                     "shape_keys": sorted(set(d) - {"id", "expect"}),
                     "advertised_family": family})
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("duplicate descriptor IDs")
    counts = dict(Counter(d["advertised_family"] for d in rows))
    write_json("DESCRIPTORS.json", {"checked_by_execution": 0, "count": len(rows), "counts": counts,
                                    "descriptors": rows})
    return {"count": len(rows), "counts": counts}


def roster():
    # Bind expectations before generation and preserve every edit roster label.
    counts, labels = {}, []
    for sid, text in SEEDS.items():
        toks = text.split(" ")
        n = len(toks)
        a = sum(t in ALPHABET for t in toks)
        by_kind = {"seed": 1, "delete": n, "replace": len(ALPHABET) * n - a,
                   "insert": len(ALPHABET) * (n + 1), "prefix": n}
        counts[sid] = {"tokens": n, "alphabet_occurrences": a, "by_operation": by_kind,
                       "label_count": sum(by_kind.values())}
    if sum(c["label_count"] for c in counts.values()) > LABEL_LIMIT:
        raise Capped("derived label count")

    def add(sid, operation, tokens, index=None, old=None, new=None):
        if len(labels) == LABEL_LIMIT:
            raise Capped("generated label count")
        src = " ".join(tokens)
        bounded_shape(src, len(tokens))
        row = {"label": f"L{len(labels) + 1:04d}", "seed": sid, "operation": operation,
               "token_count": len(tokens), "source": src}
        if index is not None:
            row["index"] = index
        if operation in ("insert", "replace", "delete"):
            row["edit_byte_in_candidate"] = (
                sum(len(t) + 1 for t in tokens[:index]) if index < len(tokens) else len(src)
            )
        if old is not None:
            row["old"] = old
        if new is not None:
            row["new"] = new
        labels.append(row)

    for sid, text in SEEDS.items():
        toks = text.split(" ")
        add(sid, "seed", toks)
        for p, tok in enumerate(toks):
            add(sid, "delete", toks[:p] + toks[p + 1:], p, old=tok)
        for p, tok in enumerate(toks):
            for new in ALPHABET:
                if new != tok:
                    add(sid, "replace", toks[:p] + [new] + toks[p + 1:], p, old=tok, new=new)
        for p in range(len(toks) + 1):
            for new in ALPHABET:
                add(sid, "insert", toks[:p] + [new] + toks[p:], p, new=new)
        for p in range(len(toks)):
            add(sid, "prefix", toks[:p], p)
    for sid, c in counts.items():
        pool = [r for r in labels if r["seed"] == sid]
        if Counter(r["operation"] for r in pool) != c["by_operation"]:
            raise AssertionError("generated roster/derivation disagreement")
        c["unique_count"] = len({r["source"] for r in pool})
    return counts, labels


def signature(observation):
    # The comparable instrumented fields; step counts measure different machines.
    return {key: value for key, value in observation.items() if key != "transitions"}


def summarize(cases, labels, observations):
    by_case = {r["case"]: r for r in cases}
    successes = [r["case"] for r in cases if observations[r["case"]]["result"]["status"] == "READ"]
    read_set = set(successes)
    by_label = Counter(r["operation"] for r in labels if r["case"] in read_set)
    by_seed_label = {s: dict(Counter(r["operation"] for r in labels
                       if r["seed"] == s and r["case"] in read_set)) for s in SEEDS}
    label_classes = defaultdict(list)
    for label in labels:
        label_classes[label["case"]].append(label)

    def witness(cid):
        c = by_case[cid]
        return {"case": cid, "source": c["source"], "tokens": c["token_count"]}

    categories = {name: set() for name in (
        "empty_parameters", "empty_apply", "parameter_comma_then_close", "argument_comma_then_close",
        "parameter_missing_separator", "argument_missing_separator", "stray_equals", "body_stray_equals",
        "extra_closing_bracket", "declaration_boundary", "unfinished_application_at_declaration_word",
        "complete_prefix", "nonempty_complete_prefix",
    )}
    states, diagnostic_strings = defaultdict(list), defaultdict(list)
    prefix_success = []
    after_edit = []
    edit_reads = []

    for c in cases:
        cid = c["case"]
        obs = observations[cid]
        out = obs["result"]
        for edge in obs["edges"]:
            categories[edge["edge"]].add(cid)
        ls = label_classes[cid]
        if cid in read_set:
            ps = [r["label"] for r in ls if r["operation"] == "prefix"]
            if ps:
                categories["complete_prefix"].add(cid)
                if c["token_count"]:
                    categories["nonempty_complete_prefix"].add(cid)
                prefix_success.append(dict(witness(cid), prefix_labels=ps,
                                           definitions=len(out["definitions"])))
            edit_reads.extend(r["label"] for r in ls if r["operation"] in ("delete", "replace", "insert"))
            continue
        site = obs["refusal_site"]
        states[site].append(cid)
        diagnostic_strings[out["expected"]].append(cid)
        spelling = out["actual"].get("spelling")
        if spelling is None:
            continue
        for label in ls:
            anchor = label.get("edit_byte_in_candidate")
            if anchor is not None and out["at"]["source_offset"] > anchor:
                after_edit.append((cid, label["label"]))
        word = spelling[0].isalpha() or spelling[0] == "_"
        digit = spelling[0].isdigit()
        if spelling == "]":
            if site == "parameter_after_comma":
                categories["parameter_comma_then_close"].add(cid)
            if site == "argument_after_comma":
                categories["argument_comma_then_close"].add(cid)
            if site == "top" and obs["completed_definitions"]:
                categories["extra_closing_bracket"].add(cid)
        if spelling == "=":
            categories["stray_equals"].add(cid)
            if site == "body":
                categories["body_stray_equals"].add(cid)
        if site == "parameter_separator" and word:
            categories["parameter_missing_separator"].add(cid)
        if site == "argument_separator" and (word or digit):
            categories["argument_missing_separator"].add(cid)
            if spelling == "def":
                categories["unfinished_application_at_declaration_word"].add(cid)

    def min_and_count(ids):
        chosen = witness(min(ids)) if ids else None
        return {"unique_count": len(ids), "smallest": chosen}

    def category_row(name, ids):
        row = min_and_count(ids)
        row["present"] = bool(ids)
        row["read_unique_count"] = len(ids & read_set)
        row["smallest_read"] = witness(min(ids & read_set)) if ids & read_set else None
        row["label_count"] = sum(
            sum(label["operation"] == "prefix" for label in label_classes[cid])
            if name.endswith("complete_prefix") else len(label_classes[cid])
            for cid in ids
        )
        return row

    first = dict(witness(after_edit[0][0]), label=after_edit[0][1]) if after_edit else None
    return {"unique_read": len(successes), "unique_refused": len(cases) - len(successes),
            "labelled_read": sum(by_label.values()), "labelled_refused": len(labels) - sum(by_label.values()),
            "labelled_read_by_operation": dict(by_label), "labelled_read_by_seed_operation": by_seed_label,
            "successful_edit_label_count": len(edit_reads),
            "successful_edit_unique_count": sum(
                any(r["operation"] in ("delete", "replace", "insert") for r in label_classes[cid])
                for cid in successes),
            "smallest_successful_edit": (dict(witness(min(cid for cid in successes if
                                            any(r["operation"] in ("delete", "replace", "insert")
                                                for r in label_classes[cid]))))
                                        if edit_reads else None),
            "refusal_sites": {k: min_and_count(v) for k, v in states.items()},
            "expected_descriptions": {k: min_and_count(v) for k, v in diagnostic_strings.items()},
            "transition_categories": {k: category_row(k, v) for k, v in categories.items()},
            "complete_prefixes": prefix_success,
            "first_impossible_token_later_than_edit": {
                "label_count": len(after_edit), "smallest": first,
            }}


def predict(descriptor):
    counts, labels = roster()
    unique = sorted({(row["token_count"], row["source"].encode("ascii")) for row in labels})
    cases = [{"case": f"C{i:04d}", "source": raw.decode("ascii"), "token_count": n, "byte_count": len(raw)}
             for i, (n, raw) in enumerate(unique, 1)]
    by_source = {r["source"]: r["case"] for r in cases}
    for label in labels:
        label["case"] = by_source[label.pop("source")]
    predicted = {c["case"]: recursive(c["source"]) for c in cases}
    summary = summarize(cases, labels, predicted)
    if summary["labelled_read_by_operation"].get("seed") != 3 or not summary["successful_edit_label_count"]:
        raise AssertionError("valid seeds and surviving edits required")
    descriptor_summary = inventory(descriptor)
    write_jsonl("SYNTHETIC.jsonl", cases)
    write_json("EDITS.json", {"limits": {"labels": LABEL_LIMIT, "tokens": TOKEN_LIMIT,
                                        "ascii_bytes": BYTE_LIMIT, "transitions_per_model_per_case": STEP_LIMIT,
                                        "memory_bytes": MEMORY_LIMIT},
                             "alphabet": ALPHABET, "seeds": SEEDS, "derived_and_generated_roster": counts,
                             "counts": {"labels": len(labels), "unique": len(cases)},
                             "labels": labels, "unique_predictions": predicted,
                             "summary": summary, "descriptor_inventory": descriptor_summary})
    print(json.dumps({"phase": "recursive predictions only", "labels": len(labels), "unique": len(cases),
                      "max_tokens": max(c["token_count"] for c in cases),
                      "max_bytes": max(c["byte_count"] for c in cases),
                      "max_recursive_transitions": max(r["transitions"] for r in predicted.values()),
                      "descriptor_rows_read_inertly": descriptor_summary["count"],
                      "predict_sha256": sha256(file_bytes("EDITS.json", 8 * 1024 * 1024)).hexdigest()},
                     sort_keys=True))


def check(edits_sha):
    raw = file_bytes("EDITS.json", 8 * 1024 * 1024)
    if sha256(raw).hexdigest() != edits_sha:
        raise SystemExit("STOP: pre-check predictions digest mismatch")
    p = json.loads(raw)
    cases = [json.loads(line) for line in file_bytes("SYNTHETIC.jsonl", 1024 * 1024).splitlines()]
    counts, labels, expected = p["counts"], p["labels"], p["unique_predictions"]
    if len(labels) > LABEL_LIMIT or len(cases) > LABEL_LIMIT:
        raise Capped("loaded label or unique case count")
    ids = [c["case"] for c in cases]
    if (counts != {"labels": len(labels), "unique": len(cases)} or len(set(ids)) != len(ids)
            or len({c["source"] for c in cases}) != len(ids) or set(ids) != set(expected)
            or {r["case"] for r in labels} != set(ids)):
        raise ValueError("bad census case join")
    if cases != sorted(cases, key=lambda c: (c["token_count"], c["source"].encode("ascii"))):
        raise ValueError("bad witness ordering")
    for c in cases:
        if len(scan_bytes(c["source"])) != c["token_count"] or len(c["source"]) != c["byte_count"]:
            raise ValueError("bad synthetic dimensions")
    got = {c["case"]: pending(c["source"]) for c in cases}
    diff = [c for c in cases if signature(got[c["case"]]) != signature(expected[c["case"]])]
    expected_summary = p["summary"]
    got_summary = summarize(cases, labels, got)
    controls = {}
    for m in MUTANTS:
        differing_ids = []
        witness = None
        max_transitions = 0
        for c in cases:
            cid = c["case"]
            g = pending(c["source"], m)
            max_transitions = max(max_transitions, g["transitions"])
            # A mutant must change the reader result, not merely test instrumentation.
            if g["result"] != expected[cid]["result"]:
                differing_ids.append(cid)
                if witness is None:
                    witness = dict(c, predicted=expected[cid]["result"], altered=g["result"])
        controls[m] = {"compared_unique": len(cases), "different_unique": len(differing_ids),
                       "different_case_ids": differing_ids, "minimum_witness": witness,
                       "max_transitions": max_transitions}
    killed = sum(v["different_unique"] > 0 for v in controls.values())
    verdict = "AGREE" if not diff and expected_summary == got_summary and killed == len(MUTANTS) else "DISAGREE"
    write_json("RESULTS.json", {"verdict": verdict, "frozen_edits_sha256": edits_sha,
                               "pending_unique_runs": len(got),
                               "mutation_unique_runs": len(got) * len(MUTANTS),
                               "capped": 0, "native_runs": 0, "descriptor_runs": 0,
                               "different_cases": len(diff),
                               "minimum_counterexample": (dict(diff[0], predicted=expected[diff[0]["case"]],
                                                         actual=got[diff[0]["case"]]) if diff else None),
                               "summary_agreement": expected_summary == got_summary, "summary": got_summary,
                               "max_pending_transitions": max(g["transitions"] for g in got.values()),
                               "max_mutant_transitions": max(v["max_transitions"] for v in controls.values()),
                               "controls": controls, "actual": got})
    print(json.dumps({"phase": "pending-application comparison then serial mutant controls",
                      "verdict": verdict, "different": len(diff), "unique_comparisons": len(got),
                      "labelled_joins": len(labels), "controls_killed": killed, "controls": len(controls),
                      "mutation_comparisons": len(got) * len(controls), "capped": 0,
                      "max_pending_transitions": max(g["transitions"] for g in got.values()),
                      "max_mutant_transitions": max(v["max_transitions"] for v in controls.values()),
                      "read": got_summary["unique_read"], "refused": got_summary["unique_refused"]},
                     sort_keys=True))
    if verdict != "AGREE":
        raise SystemExit(1)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    commands.add_parser("predict").add_argument("--descriptor", required=True)
    commands.add_parser("check").add_argument("--edits-sha", required=True)
    args = cli.parse_args()
    limits = resource.getrlimit(resource.RLIMIT_AS)
    if any(v == resource.RLIM_INFINITY or v > MEMORY_LIMIT for v in limits):
        raise SystemExit("STOP: both RLIMIT_AS limits must be at most 1 GiB")
    print(json.dumps({"rlimit_as_soft_hard_bytes": limits}, sort_keys=True))
    try:
        if args.command == "predict":
            predict(args.descriptor)
        else:
            check(args.edits_sha)
    except Capped as ex:
        raise SystemExit(f"CAPPED: {ex}")
    print(json.dumps({"peak_rss_kib_linux": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}))


if __name__ == "__main__":
    main()
