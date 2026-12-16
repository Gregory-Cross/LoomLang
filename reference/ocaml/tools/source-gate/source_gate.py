"""Check full or changed staged Loom OCaml probe sources."""

from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
import json
from pathlib import Path
import re
import stat
import sys

import source_guard as guard
from compiler_tree import StateLimit, check_state_count


class Refused(guard.ScanError):
    pass


SOURCE_NAMES = set(guard.IMPLEMENTATIONS + guard.INTERFACES)
RULE_FIELDS = {
    "rule", "file", "baseline_witness_lines", "baseline_selected_lines",
    "first_line", "witness_sha256", "whole_file_dependencies", "reason", "source_anchors",
}
PATH_KINDS = {"reporter-callee-access", "reporter-callee-pattern", "reporter-only-binding-access"}
DIRECT_KINDS = {
    "uncovered-primitive", "uncovered-short-circuit-operand", "unclassified-condition",
    "uncovered-pattern-arm", "uncovered-pattern-selector", "uncovered-pattern-test",
    "reporter-access", "uncovered-comparison-helper-call", "reporter-pattern-projection",
}
ALWAYS_RETAIN = {
    "guard-payload-reference": "retained-payload-reference",
    "unresolved-guard-identity": "retained-unresolved-guard-identity",
    "indirect-guard-reference": "retained-indirect-guard-reference",
    "unproven-guard-consumer": "retained-unproven-guard-consumer",
    "reporter-dynamic-callee": "retained-dynamic-target-unresolved",
    "unrecognized-guard-call": "retained-unrecognized-guard-call",
    "discarded-guard-answer": "retained-discarded-guard-answer",
}


# These kinds require guard-flow review under the I4 zero rule. The remaining
# known inventory kinds are carried for closure by area in the open item.
GUARD_FLOW_KINDS = frozenset({
    "discarded-guard-answer", "unproven-guard-consumer", "unrecognized-guard-call",
    "indirect-guard-reference", "unresolved-guard-identity", "guard-payload-reference",
})
OPEN_ITEM_KINDS = DIRECT_KINDS | PATH_KINDS | {"reporter-dynamic-callee"}

def disposition(kind):
    if kind in GUARD_FLOW_KINDS:
        return "guard-flow"
    if kind in OPEN_ITEM_KINDS:
        return "open-item"
    raise Refused(f"unknown finding disposition: {kind}")


def require(condition, message):
    if not condition:
        raise Refused(message)


def digest(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def read_file(path):
    status = path.lstat()
    require(stat.S_ISREG(status.st_mode) and
            not getattr(status, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT,
            f"expected a plain file: {path}")
    return guard.read_bytes(path)


def json_object(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, f"duplicate JSON member: {key}")
            result[key] = value
        return result

    def invalid_constant(value):
        raise Refused(f"invalid JSON constant: {value}")

    value = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=invalid_constant)
    require(isinstance(value, dict), "expected a JSON object")
    return value


def load_stage(directory, manifest):
    raw = read_file(manifest)
    build = json_object(raw)
    members = build.get("source_inputs")
    require(build.get("profile") == "probe" and isinstance(members, list) and
            len(members) == len(SOURCE_NAMES), "expected 18 source bindings for the probe profile")
    records = {}
    for row in members:
        require(isinstance(row, dict), "invalid source binding")
        name, length, sha = row.get("path"), row.get("bytes"), row.get("sha256")
        require(isinstance(name, str) and name in SOURCE_NAMES and name not in records and
                type(length) is int and 0 <= length <= guard.MAX_FILE_BYTES and digest(sha),
                f"invalid or repeated staged source binding: {name!r}")
        records[name] = (length, sha)
    inputs = {}
    for name in sorted(records):
        data = read_file(directory / name)
        require((len(data), guard.sha(data)) == records[name], f"staged source binding mismatch: {name}")
        inputs[name] = data
    return inputs, guard.sha(raw)


def span(value):
    return (isinstance(value, list) and len(value) == 2 and
            all(type(line) is int for line in value) and 0 < value[0] <= value[1])


def nonempty_text(value):
    return isinstance(value, str) and bool(value.strip())


def validate_rules(rows, state_counts=None):
    require(isinstance(rows, list) and len(rows) <= 12, "invalid scope rule sequence")
    indexed = {}
    for rule in rows:
        require(isinstance(rule, dict) and set(rule) == RULE_FIELDS, "invalid scope rule fields")
        key, file = rule["rule"], rule["file"]
        require(nonempty_text(key) and key not in indexed and isinstance(file, str) and
                file in SOURCE_NAMES and file.endswith(".ml"), "invalid or repeated scope rule")
        witness, selected = rule["baseline_witness_lines"], rule["baseline_selected_lines"]
        require(span(witness) and span(selected) and
                witness[0] <= selected[0] <= selected[1] <= witness[1], f"invalid scope range: {key}")
        require(isinstance(rule["first_line"], str) and digest(rule["witness_sha256"]) and
                nonempty_text(rule["reason"]), f"invalid scope witness: {key}")
        dependencies = rule["whole_file_dependencies"]
        require(isinstance(dependencies, dict) and file in dependencies and
                all(name in SOURCE_NAMES and digest(sha) for name, sha in dependencies.items()),
                f"invalid scope dependencies: {key}")
        anchors = rule["source_anchors"]
        require(isinstance(anchors, list) and anchors, f"invalid anchors: {key}")
        check_state_count(state_counts, "scope_anchors", len(anchors), key)
        for anchor in anchors:
            require(isinstance(anchor, dict) and set(anchor) == {"file", "line", "source"} and
                    isinstance(anchor["file"], str) and anchor["file"] in SOURCE_NAMES and
                    type(anchor["line"]) is int and anchor["line"] > 0 and
                    isinstance(anchor["source"], str), f"invalid source anchor: {key}")
        indexed[key] = rule
    return indexed


def load_rules(path, expected_sha, manifest, state_counts=None):
    builtin = json_object(read_file(Path(__file__).with_name("scope-rules.json")))
    require(set(builtin) == {"rules"}, "invalid built-in scope rules")
    defaults = validate_rules(builtin["rules"], state_counts)
    require(len(defaults) == 12, "incomplete built-in scope rules")
    if path is None:
        return defaults, {}, None
    raw = read_file(path)
    require(digest(expected_sha) and guard.sha(raw) == expected_sha, "scope rule SHA-256 mismatch")
    current = json_object(raw)
    require(set(current) in ({"manifest", "rules"}, {"manifest", "rules", "private_callers"}) and
            current["manifest"] == manifest, "scope rules do not bind this probe manifest")
    require(isinstance(current.get("private_callers", []), list), "invalid private caller notes")
    replacements = validate_rules(current["rules"], state_counts)
    require(replacements and replacements.keys() <= defaults.keys(), "empty or unknown scope rule replacement")
    for key, rule in replacements.items():
        previous = defaults[key]
        require(previous["file"] == rule["file"] and
                previous["whole_file_dependencies"].keys() <= rule["whole_file_dependencies"].keys(),
                f"scope replacement omits a required dependency: {key}")
    return {**defaults, **replacements}, replacements, expected_sha


def active_regions(rules, strict, inputs, units):
    lines = {name: raw.splitlines(keepends=True) for name, raw in inputs.items()}
    regions = defaultdict(list)
    audit = []
    for key, rule in rules.items():
        file = rule["file"]
        start, end = rule["baseline_witness_lines"]
        first, last = rule["baseline_selected_lines"]
        drift = [name for name, sha in rule["whole_file_dependencies"].items() if units[name].digest != sha]
        selected = None
        if (not drift and end <= len(lines[file]) and
                lines[file][start - 1].decode("utf-8").rstrip("\r\n") == rule["first_line"] and
                guard.sha(b"".join(lines[file][start - 1:end])) == rule["witness_sha256"]):
            selected = [first, last]
            for i, token in enumerate(units[file].tokens):
                if first <= token.line <= last:
                    regions[file, i].append(key)
        if key in strict:
            require(selected is not None, f"scope rule witness or dependency drift: {key}")
            for anchor in rule["source_anchors"]:
                source = lines[anchor["file"]]
                line = anchor["line"]
                require(line <= len(source) and source[line - 1].decode("utf-8").rstrip("\r\n") == anchor["source"],
                        f"scope rule source anchor drift: {key}")
        elif not drift:
            require(selected is not None, f"invalid built-in scope witness: {key}")
        audit.append({"rule": key, "file": file, "active_selected_lines": selected,
                      "drifted_dependencies": drift})
    return regions, audit


def evidence(row, units, sites):
    def point(location):
        file = location["file"]
        index = sites[file][location["line"], location["column"]]
        require(units[file].text(index) == location["token"], "inconsistent scanner token coordinate")
        return file, index

    return (
        point(row),
        tuple(point(location) for location in row.get("path", ())),
        tuple(point(location) for location in row.get("comparison_sites", ())),
        point(row["operator"]) if "operator" in row else None,
    )


def scope_reason(row, points, units, regions):
    """Return the inherited scope disposition, with open handling of new scanner kinds."""
    root, effects, comparisons, operator = points
    kind = row["kind"]
    root_rules = regions.get(root, ())
    target_rules = regions.get(effects[-1], ()) if effects else ()
    if kind in PATH_KINDS:
        require(effects, f"missing effect path: {kind}")
        if "wire-guard-operands" in target_rules:
            return "wire-guard-operands", True
        common = set(root_rules).intersection(target_rules)
        post = sorted(key for key in common if key.startswith("post-first-"))
        if post and all(post[0] in regions.get(hop, ()) for hop in effects):
            return post[0], True
        return "retained-caller-or-effect-requires-proof", False
    if kind in ALWAYS_RETAIN:
        return ALWAYS_RETAIN[kind], False
    require(kind in DIRECT_KINDS, f"unknown scanner finding kind: {kind}")
    file, index = root
    reason = "no-exact-scope-proof"
    for rule in root_rules:
        if rule.startswith("design-e-") and (units[file].tokens[index].probe or kind.startswith("reporter-")):
            reason = "retained-decoder-observer-boundary"
        elif operator is not None and rule not in regions.get(operator, ()):
            reason = "retained-short-circuit-crosses-scope"
        elif comparisons and not all(rule in regions.get(callee, ()) for callee in comparisons):
            reason = "retained-helper-has-shared-or-unresolved-comparison"
        else:
            return rule, True
    return reason, False


@dataclass
class Edition:
    units: dict
    entries: list
    summary: dict


def classify(inputs, rules, strict, ocaml_root=None, state_counts=None):
    report, units = guard.indexed_inventory(inputs, ocaml_root=ocaml_root, state_counts=state_counts)
    sites = {name: {(tok.line, tok.column): i for i, tok in enumerate(unit.tokens)}
             for name, unit in units.items()}
    regions, audit = active_regions(rules, strict, inputs, units)
    entries = []
    scope = Counter()
    for row in report["findings"]:
        points = evidence(row, units, sites)
        reason, excluded = scope_reason(row, points, units, regions)
        entries.append((row, points, reason, excluded))
        scope[reason] += 1
    summary = {key: report[key] for key in ("source_sha256", "tokens", "reporter_states", "recognized_guard_calls")}
    categories = ("expressions", "patterns", "sort_expressions", "module_expressions",
                  "module_sorts", "signature_items", "identifier_occurrences", "occurrences_without_unique_uid")
    summary.update(scope_rules=audit, scope_counts=dict(scope),
                   unresolved_source_spans={n: u.unresolved_occurrences for n, u in units.items()},
                   typed_inventory={name: dict(zip(categories, unit.typed_counts, strict=True))
                                    for name, unit in units.items()})
    return Edition(units, entries, summary)


def signatures(unit):
    return [(token.kind, token.text, token.probe) for token in unit.tokens]


def unique_windows(tokens, width):
    starts = {}
    for i in range(len(tokens) - width + 1):
        window = tuple(tokens[i:i + width])
        starts[window] = -1 if window in starts else i
    return starts


def increasing_pairs(pairs):
    # Longest monotone sequence. Insertions shift coordinates without declaring
    # the matched code changed. Out-of-order blocks lose their correspondence.
    tails, last, predecessors = [], [], []
    for i, (old, _) in enumerate(pairs):
        rank = bisect_left(tails, old)
        predecessors.append(last[rank - 1] if rank else None)
        if rank == len(tails):
            tails.append(old)
            last.append(i)
        else:
            tails[rank], last[rank] = old, i
    chain = []
    current = last[-1] if last else None
    while current is not None:
        chain.append(pairs[current])
        current = predecessors[current]
    return reversed(chain)


@dataclass
class Alignment:
    previous: list
    inserted: list
    deletions: list
    deleted_old: list
    interface_changed: bool


def align(old, new, interface_changed=False):
    old_tokens, new_tokens = signatures(old), signatures(new)
    width = 5
    previous = [None] * len(new_tokens)
    deletions = []
    deleted_old = [False] * len(old_tokens)
    relocated = [False] * len(new_tokens)

    def gap(a, b, c, d):
        while a < b and c < d and old_tokens[a] == new_tokens[c]:
            previous[c] = a
            a, c = a + 1, c + 1
        while a < b and c < d and old_tokens[b - 1] == new_tokens[d - 1]:
            b, d = b - 1, d - 1
            previous[d] = b
        if a < b:
            deletions.append(d)
            deleted_old[a:b] = [True] * (b - a)

    if old_tokens == new_tokens:
        gap(0, len(old_tokens), 0, len(new_tokens))
    else:
        before = unique_windows(old_tokens, width)
        after = unique_windows(new_tokens, width)
        pairs = sorted(((before[window], end) for window, end in after.items()
                        if end >= 0 and before.get(window, -1) >= 0), key=lambda pair: pair[1])
        # A pair of reordered blocks has two possible interpretations. Mark
        # both sides of every inversion even if one survives the monotone join.
        greatest = -1
        for old_start, new_start in pairs:
            if old_start < greatest:
                relocated[new_start:new_start + width] = [True] * width
            greatest = max(greatest, old_start)
        least = len(old_tokens)
        for old_start, new_start in reversed(pairs):
            if old_start > least:
                relocated[new_start:new_start + width] = [True] * width
            least = min(least, old_start)
        a = c = 0
        for b, d in increasing_pairs(pairs):
            if b < a or d < c:
                continue
            gap(a, b, c, d)
            previous[d:d + width] = range(b, b + width)
            a, c = b + width, d + width
        gap(a, len(old_tokens), c, len(new_tokens))
    inserted = [0]
    for match, moved in zip(previous, relocated, strict=True):
        inserted.append(inserted[-1] + (match is None or moved))
    deleted = [0]
    for removed in deleted_old:
        deleted.append(deleted[-1] + removed)
    return Alignment(previous, inserted, deletions, deleted, interface_changed)


def evidence_points(points):
    root, effects, comparisons, operator = points
    yield root
    yield from effects
    yield from comparisons
    if operator is not None:
        yield operator


def context(unit, index):
    if (owner := unit.owner.get(index)) is not None:
        binding = unit.bindings[owner]
        return binding.start, binding.end
    parent = unit.tokens[index].parent
    return (parent, unit.tokens[parent].mate + 1) if parent >= 0 else (index, index + 1)


def point_changed(point, base, subject, alignments):
    file, index = point
    alignment = alignments[file]
    previous = alignment.previous[index]
    if alignment.interface_changed or previous is None:
        return True
    lo, hi = context(subject.units[file], index)
    old_lo, old_hi = context(base.units[file], previous)
    return (alignment.inserted[hi] != alignment.inserted[lo] or
            alignment.deleted_old[old_hi] != alignment.deleted_old[old_lo] or
            bisect_right(alignment.deletions, lo) != bisect_left(alignment.deletions, hi))


def finding_key(row, points, translate=lambda point: point):
    root, effects, comparisons, operator = points
    locations = (translate(root), tuple(map(translate, effects)),
                 tuple(map(translate, comparisons)), translate(operator) if operator else ())
    details = {key: value for key, value in row.items()
               if key not in {"file", "line", "column", "token", "source", "path", "comparison_sites", "operator"}}
    return locations, json.dumps(details, sort_keys=True)


def changed_entries(base, subject):
    alignments = {}
    for name, unit in subject.units.items():
        before = base.units[name]
        interface = name + "i"
        changed_interface = (interface in subject.units and
                             signatures(base.units[interface]) != signatures(subject.units[interface]))
        alignments[name] = align(before, unit, changed_interface)
    # A module may pass a guard or its result through data, mutable state,
    # packages, or higher-order clients. No narrower closure certificate is
    # available here. The 18 bound unit digests cover both supply and use.
    different = any(unit.digest != base.units[name].digest for name, unit in subject.units.items())
    previous_retained = Counter(finding_key(row, points) for row, points, _, excluded in base.entries
                                if not excluded)

    def translate(point):
        file, index = point
        return file, alignments[file].previous[index]

    # Start with the same retained subject entries as full mode. The base
    # can put a current finding in scope, but cannot supply a finding.
    for row, points, reason, excluded in subject.entries:
        if excluded:
            continue
        previous = finding_key(row, points, translate)
        had_retained = previous_retained[previous] > 0
        if had_retained:
            previous_retained[previous] -= 1
        if not had_retained:
            changed = "new-finding-or-reopened-scope"
        elif different and disposition(row["kind"]) == "guard-flow":
            changed = "guard-closure-not-proven-unchanged"
        elif any(point_changed(point, base, subject, alignments) for point in evidence_points(points)):
            changed = "edited-evidence-or-owner"
        else:
            continue
        yield {**row, "scope_reason": reason, "change_reason": changed}



def edition(directory, manifest, rule_path, rule_sha, ocaml_root=None, *, state_counts=None):
    inputs, manifest_sha = load_stage(directory, manifest or directory / "build.json")
    rules, strict, rules_sha = load_rules(rule_path, rule_sha, manifest_sha, state_counts)
    result = classify(inputs, rules, strict, ocaml_root, state_counts)
    result.summary.update(manifest_sha256=manifest_sha, current_rules_sha256=rules_sha)
    return result


def state_report(state_counts):
    return {
        "state_limit": guard.MAX_STATES,
        "state_count": max((count for edition_counts in state_counts.values()
                            for count in edition_counts.values()), default=0),
        "state_counts": state_counts,
    }


def run(args, state_counts=None):
    if state_counts is None:
        state_counts = {}
    require((args.rules is None) == (args.rules_sha256 is None), "provide both --rules and --rules-sha256")
    require((args.base_rules is None) == (args.base_rules_sha256 is None),
            "provide both --base-rules and --base-rules-sha256")
    require(args.base is not None or (args.base_manifest is None and args.base_rules is None),
            "base options require --base")
    subject = edition(args.sources, args.manifest, args.rules, args.rules_sha256, args.ocaml_root,
                      state_counts=state_counts.setdefault("subject", {}))
    report = {"mode": "changed" if args.base else "full", "subject": subject.summary}
    if args.base:
        base = edition(args.base, args.base_manifest, args.base_rules, args.base_rules_sha256, args.ocaml_root,
                       state_counts=state_counts.setdefault("base", {}))
        report["base"] = base.summary
        findings = list(changed_entries(base, subject))
    else:
        findings = [{**row, "scope_reason": reason} for row, _, reason, excluded in subject.entries if not excluded]
    counts = Counter(row["kind"] for row in findings)
    for row in findings:
        row["disposition"] = disposition(row["kind"])
        if row["kind"] == "guard-payload-reference":
            row["conservative"] = True
    in_scope = {kind: n for kind, n in counts.items() if not args.base or disposition(kind) == "guard-flow"}
    report["findings_by_kind"] = dict(sorted(counts.items()))
    report["in_scope_by_kind"] = dict(sorted(in_scope.items()))
    report["in_scope_count"] = sum(in_scope.values())
    report["open_item_count"] = sum(n for kind, n in counts.items() if disposition(kind) == "open-item")
    report["findings"] = findings
    report["exit"] = int(bool(in_scope))
    if args.base:
        report["status"] = "open-guard-flow" if in_scope else "no-in-scope-guard-flow"
    else:
        report["status"] = "open" if findings else "no-retained-findings-in-mode"
    report.update(state_report(state_counts))
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--sources", required=True, type=Path, help="staged probe source directory")
    parser.add_argument("--manifest", type=Path, help="defaults to --sources/build.json")
    parser.add_argument("--rules", type=Path, help="independently reviewed current-manifest scope rules")
    parser.add_argument("--rules-sha256", help="independently pinned SHA-256 of --rules")
    parser.add_argument("--base", type=Path, help="staged baseline directory for changed mode")
    parser.add_argument("--base-manifest", type=Path, help="defaults to --base/build.json")
    parser.add_argument("--base-rules", type=Path, help="independently reviewed base-manifest scope rules")
    parser.add_argument("--base-rules-sha256", help="independently pinned SHA-256 of --base-rules")
    parser.add_argument("--ocaml-root", type=Path, help="distribution containing ocaml/bin and ocaml/lib/ocaml")
    args = parser.parse_args(argv)
    state_counts = {}
    try:
        report = run(args, state_counts)
    except (OSError, ValueError, KeyError, RecursionError, MemoryError) as error:
        message = str(error) or type(error).__name__
        report = {"exit": 2, "status": "capped" if message.startswith("CAPPED") else "refused",
                  "error": message}
        if isinstance(error, StateLimit):
            side = next(reversed(state_counts))
            counters = state_counts[side]
            counters[error.counter] = max(error.count, counters.get(error.counter, 0))
            report["limited_counter"] = {"edition": side, "counter": error.counter, "count": error.count}
        report.update(state_report(state_counts))
    encoder = json.JSONEncoder(ensure_ascii=True, sort_keys=True)
    for chunk in encoder.iterencode(report):
        sys.stdout.write(chunk)
    sys.stdout.write("\n")
    return report["exit"]


if __name__ == "__main__":
    sys.exit(main())
