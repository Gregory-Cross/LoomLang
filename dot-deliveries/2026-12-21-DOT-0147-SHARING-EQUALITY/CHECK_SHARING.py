#!/usr/bin/env python3
"""Bounded Python shadow of the pinned local immutable value interface; no OCaml execution."""
import argparse
import gzip
import hashlib
import io
import json
import resource
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

PIN = "928720a550f0a51cc93b88a417163b16562f5a94"
FILES = {
    "compiler/VALUES.md": "cea9e22c062ae950aad5d1faf7be72965a7147f18bb8189ad5b7e12143d621c5",
    "compiler/src/value.ml": "9266d20ca8f273e09ec7fd0c5c8dfb98f5fa3654620940162ef78c2f3d39b057",
    "compiler/src/value.mli": "95ba1b92b0887da089bdfa7e5fc3e2bfc882f0ebdfaba7bce17de49552e5b6a5",
    "compiler/fixtures/boundaries/value_counts.ml": "e9e8bc3714d0ea315f84a20d0a1cb0a93c18b83c613f8d86dbb23958ba40eafb",
}
OUT = Path(__file__).resolve().parent
P = 1_000_000_007
MAX_MEMORY = 1 << 30
MAX_SOURCE_BYTES = 1 << 18
MAX_NODES = 512
MAX_REQUESTS = 4096
MAX_VISITS = 32
NWORDS = 256
WORD_WIDTH = 8


class CapReached(Exception):
    pass


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def count_map(items):
    return {str(k): v for k, v in sorted(items.items())}


def verify_inputs(root, fixture):
    texts = {}
    for name, expected in FILES.items():
        path = root / name
        require(path.stat().st_size < MAX_SOURCE_BYTES, f"source exceeds read limit: {name}")
        raw = path.read_bytes()
        require(hashlib.sha256(raw).hexdigest() == expected, f"public digest mismatch: {name}")
        texts[name] = raw.decode("utf-8")
        print("pin source OK", name, expected, flush=True)
    a, b = (fixture["alphabet"][key] for key in "AB")
    docs = texts["compiler/VALUES.md"]
    source_fixture = texts["compiler/fixtures/boundaries/value_counts.ml"]
    require(a != b and all(n.isascii() and n.isdecimal() and not n.startswith("0") for n in (a, b)),
            "the pinned leaves must have distinct, canonical ASCII natural headers")
    require(
        f"`{a}` and `{b}` both hash to `{fixture['local_natural_summary']}`." in docs
        and f'let collision_left = "{a}"' in source_fixture
        and f'let collision_right = "{b}"' in source_fixture,
        "supplied fixture does not match the public specifications",
    )


def local_fold(raw):
    state = 0
    for byte in raw:
        state = (257 * state + byte + 1) % P
    return state


def fingerprint(kind, data):
    if kind == "builtin_none":
        return local_fold(b"O\n")
    if kind == "natural":
        return local_fold(f"N{data}\n".encode("ascii"))
    header = f"T{len(data)}\n".encode("ascii")
    suffix = b"".join(child.summary.to_bytes(4, byteorder="little") for child in data)
    return local_fold(header + suffix)


def verify_documented_leaves(fixture):
    evidence = {}
    for key in "AB":
        raw = f"N{fixture['alphabet'][key]}\n".encode("ascii")
        folded = local_fold(raw)
        expanded = sum((byte + 1) * pow(257, len(raw) - index - 1, P)
                       for index, byte in enumerate(raw)) % P
        require(folded == expanded == fixture["local_natural_summary"],
                f"documented local summary does not verify for leaf {key}")
        evidence[key] = {"natural": fixture["alphabet"][key], "header_ascii_hex": raw.hex(),
                         "folded_summary": folded, "expanded_sum_summary": expanded}
    require(int(evidence["A"]["natural"]) != int(evidence["B"]["natural"]),
            "fixture leaves unexpectedly have equal content")
    return evidence


@dataclass(eq=False, frozen=True, slots=True)
class Node:
    number: int
    kind: str
    summary: int
    data: object


@dataclass
class Observation:
    decision: bool
    path: str | None
    visits: int
    detail: str
    physical: int
    visited_inserts: int
    visited_hits: int
    outer_siblings_dropped: int
    trace: list | None

    def signature(self):
        return self.decision, self.path, self.visits

    def report(self):
        return {
            "equal": self.decision, "mismatch_path": self.path, "visits": self.visits,
            "terminal": self.detail, "identity_shortcuts": self.physical,
            "visited_inserts": self.visited_inserts, "visited_hits": self.visited_hits,
            "outer_siblings_dropped": self.outer_siblings_dropped, "trace": self.trace,
        }


def compare(left, right, *, fault=None, persistent=None, trace=False):
    # value.ml:58–86. Each pending frame has (left fields, right fields,
    # next position ordinal, parent path). The back of the stack is top.
    pending = []
    selected = (left, right, "")
    visited = set() if persistent is None else persistent
    visits = physical = adds = hits = dropped = 0
    events = [] if trace else None

    def finish(decision, path, detail):
        return Observation(decision, path, visits, detail, physical, adds, hits, dropped, events)

    def event(path, gate):
        if events is not None:
            events.append({"path": path, "gate": gate})

    while True:
        if selected is None:
            # advance: drain finished frames, then schedule a single next field.
            if not pending:
                return finish(True, None, "pending_exhausted")
            xs, ys, ordinal, parent_path = pending[-1]
            width = len(xs)
            stop = min(width, 1) if fault == "first_field_only" else width
            if ordinal == stop:
                pending.pop()
                continue
            index = width - 1 - ordinal if fault == "reverse" else ordinal
            pending[-1] = (xs, ys, ordinal + 1, parent_path)
            selected = xs[index], ys[index], parent_path + str(index)
            continue

        # visit: count all entries including physical identity and failure.
        a, b, path = selected
        selected = None
        visits += 1
        if visits >= MAX_VISITS:
            raise CapReached("comparison visits reached configured cap")
        if a is b:
            physical += 1
            event(path, "physical_identity")
            if fault == "identity_return":
                return finish(True, None, "immediate_identity_return")
        elif a.summary != b.summary:
            event(path, "summary_mismatch")
            return finish(False, path, "summary_mismatch")
        elif fault == "summary_accept":
            event(path, "summary_accepted")
        elif a.kind != b.kind:
            event(path, "kind_mismatch")
            return finish(False, path, "kind_mismatch")
        elif a.kind == "builtin_none":
            event(path, "both_none")
        elif a.kind == "natural":
            if a.data != b.data:
                event(path, "natural_mismatch")
                return finish(False, path, "natural_mismatch")
            event(path, "same_natural")
        elif a.kind == "tuple":
            xs, ys = a.data, b.data
            if len(xs) != len(ys):
                event(path, "width_mismatch")
                return finish(False, path, "width_mismatch")
            key = (a.number, b.number)
            if key in visited:
                hits += 1
                event(path, "ordered_pair_seen")
            else:
                visited.add(key)
                adds += 1
                event(path, "expand_tuple")
                if fault == "drop_outer":
                    dropped += sum(i < len(fields) for fields, _, i, _ in pending)
                    pending.clear()
                pending.append((xs, ys, 0, path))
        else:
            raise ValueError("unknown node kind")


NONE = Node(0, "builtin_none", fingerprint("builtin_none", None), None)


class Store:
    def __init__(self):
        self.nodes = [NONE]
        self.buckets = defaultdict(list, {NONE.summary: [NONE]})
        self.catalog = {}
        self.words_by_number = {}
        self.requests = Counter()
        self.new_nodes = Counter({0: 1})     # one builtin, not a construction request
        self.lookups = Counter()
        self.lookup_visits = Counter()
        self.max_lookup_visits_per_call = 0
        self.lookups_with_visited_hits = 0

    def intern(self, kind, data, word):
        level = len(word)  # instrumentation only, not consulted by lookup
        self.requests[level] += 1
        if sum(self.requests.values()) >= MAX_REQUESTS:
            raise CapReached("construction requests reached configured cap")
        candidate = Node(len(self.nodes), kind, fingerprint(kind, data), data)
        bucket = self.buckets[candidate.summary]
        result = None
        # A deliberately specified shadow order, not the OCaml bucket order.
        for stored in bucket:
            observation = compare(stored, candidate)
            self.lookups[level] += 1
            self.lookup_visits[level] += observation.visits
            self.max_lookup_visits_per_call = max(self.max_lookup_visits_per_call, observation.visits)
            self.lookups_with_visited_hits += bool(observation.visited_hits)
            if observation.decision:
                result = stored
                break
        if result is None:
            if len(self.nodes) + 1 >= MAX_NODES:
                raise CapReached("stored nodes reached configured cap")
            self.nodes.append(candidate)
            bucket.append(candidate)
            self.new_nodes[level] += 1
            result = candidate
        # Check the interpretation independently of the equality answer.
        require(self.catalog.setdefault(word, result) is result, f"noncanonical repeat {word}")
        require(self.words_by_number.setdefault(result.number, word) == word,
                f"distinct content combined at {word}")
        return result

    def build(self, label, fixture, words):
        sequence = "AB" if label == "F" else "BA"
        leaves = {letter: self.intern("natural", int(fixture["alphabet"][letter]), letter)
                  for letter in sequence}
        indexes = range(NWORDS) if label == "F" else range(NWORDS - 1, -1, -1)
        roots = {}
        for index in indexes:
            word = words[index]
            current = [leaves[letter] for letter in word]
            stride = 1
            while len(current) > 1:
                current = [
                    self.intern("tuple", tuple([current[i], current[i+1]]),
                                word[i*stride:(i+2)*stride])
                    for i in range(0, len(current), 2)
                ]
                stride *= 2
            roots[index] = current[0]
        return roots

    def inventory(self):
        summaries = {0: {NONE.summary}} | {
            k: {node.summary for word, node in self.catalog.items() if len(word) == k}
            for k in (1, 2, 4, 8)
        }
        require(all(len(group) == 1 for group in summaries.values()),
                "a fixed shape unexpectedly has multiple local summaries")
        require(dict(self.new_nodes) == {0: 1, 1: 2, 2: 4, 4: 16, 8: 256},
                f"distinct content inventory mismatch: {self.new_nodes}")
        require(dict(self.requests) == {1: 2, 2: 1024, 4: 512, 8: 256},
                f"construction requests mismatch: {self.requests}")
        require(len(self.nodes) == len(self.catalog) + 1 == 279,
                "actual identity count does not match content count")
        # No assertion about cross-level summary comparisons as a property of
        # the value library. This expected scan count is for this shadow only.
        require(dict(self.lookups) == {1: 1, 2: 2556, 4: 4336, 8: 32640},
                f"shadow lookup comparison call count mismatch: {self.lookups}")
        return {
            "inventory_by_subtree_word_length_0_is_builtin_none": count_map(self.new_nodes),
            "construction_requests_by_word_length": count_map(self.requests),
            "reuse_hits_by_word_length": {str(k): self.requests[k] - self.new_nodes[k]
                                          for k in (1, 2, 4, 8)},
            "initial_builtin_insertions": 1,
            "nodes_total": len(self.nodes),
            "requests_total_excluding_initial_builtin": sum(self.requests.values()),
            "reuse_hits_total": sum(self.requests.values()) - len(self.catalog),
            "one_local_summary_per_level": {str(k): next(iter(v)) for k, v in summaries.items()},
            "shadow_lookup_only": {
                "scan_policy": "oldest first within exact local summary",
                "equality_calls_by_word_length": count_map(self.lookups),
                "visits_by_word_length": count_map(self.lookup_visits),
                "equality_calls_total": sum(self.lookups.values()),
                "visits_total": sum(self.lookup_visits.values()),
                "max_visits_one_comparison": self.max_lookup_visits_per_call,
                "comparisons_with_visited_hits": self.lookups_with_visited_hits,
            },
        }


def predict(word_x, word_y):
    # Independent of nodes, local summaries, identity, pending and visited.
    for index, (x, y) in enumerate(zip(word_x, word_y, strict=True)):
        if x != y:
            start, after, extra = 0, len(word_x), 0
            path = ""
            while after - start > 1:
                middle = (start + after) // 2
                if index >= middle:
                    path += "1"
                    extra += 1    # already-equal sibling interval [start,middle)
                    start = middle
                else:
                    path += "0"
                    after = middle
            return index, (False, path, 1 + len(path) + extra)
    return len(word_x), (True, None, 1)


def check_roots(label, roots, words, writer):
    prefix_counts, visits_by_prefix, visit_totals = Counter(), Counter(), Counter()
    physical_shortcuts = expansions = visited_hits = 0
    signatures = []
    for li in range(NWORDS):
        for ri in range(NWORDS):
            prefix, predicted = predict(words[li], words[ri])
            left, right = roots[li], roots[ri]
            require((left is right) == (li == ri), f"root identity check: {label} {li} {ri}")
            observation = compare(left, right)
            actual = observation.signature()
            require(actual == predicted, f"word oracle: {label} {li} {ri} {actual!r} != {predicted!r}")
            require(observation.detail == ("pending_exhausted" if actual[0] else "natural_mismatch"),
                    f"unexpected stopping gate: {label} {li} {ri}")
            require(observation.visited_hits == 0, f"unexpected memo cut: {label} {li} {ri}")
            signatures.append(actual)
            prefix_counts[prefix] += 1
            visits_by_prefix[prefix] += observation.visits
            visit_totals[observation.visits] += 1
            expansions += observation.visited_inserts
            visited_hits += observation.visited_hits
            physical_shortcuts += observation.physical
            writer.write(f"{label}\t{li}\t{ri}\t{int(actual[0])}\t"
                         f"{actual[1] if actual[1] is not None else '-'}\t{actual[2]}\n")

    for li in range(NWORDS):
        for ri in range(NWORDS):
            require(signatures[li * NWORDS + ri] == signatures[ri * NWORDS + li],
                    f"symmetry failed for {label} {li} {ri}")
        require(signatures[li * NWORDS + li] == (True, None, 1),
                f"reflexivity failed for {label} {li}")
    expected = {i: NWORDS * (1 << (7 - i)) for i in range(8)} | {8: NWORDS}
    require(dict(prefix_counts) == expected, "prefix count distribution mismatch")
    require(dict(visit_totals) == {1: 256, 4: 32768, 5: 26624, 6: 5632, 7: 256},
            "visit distribution mismatch")
    require(sum(visits_by_prefix.values()) == 300032, "total direct visits mismatch")
    report = {
        "equality_calls_total": len(signatures),
        "equal_calls": NWORDS, "unequal_calls": len(signatures) - NWORDS,
        "visits_total": sum(visits_by_prefix.values()),
        "max_visits_one_comparison": max(visit_totals),
        "by_common_prefix": {
            str(k): {
                "comparisons": prefix_counts[k], "visits_total": visits_by_prefix[k],
                "visits_per_pair": visits_by_prefix[k] // prefix_counts[k],
                "first_differing_path": f"{k:03b}" if k < 8 else None,
            }
            for k in sorted(prefix_counts)
        },
        "call_counts_by_visits": count_map(visit_totals),
        "identity_shortcuts": physical_shortcuts,
        "visited_pair_inserts": expansions,
        "visited_pair_hits": visited_hits,
        "reflexive_pairs_checked": NWORDS,
        "ordered_mirror_records_checked": len(signatures),
    }
    return signatures, report


def check_mutations(store, fixture):
    witnesses = fixture["minimal_witnesses"]
    rules = {
        "summary_accept": ("summary_accept", (True, None, 1)),
        "identity_return": ("identity_return", (True, None, 2)),
        "drop_outer": ("drop_outer", (False, "01", 4)),
        "drop_outer_after_shared": ("drop_outer", (False, "11", 5)),
        "first_field_only": ("first_field_only", (True, None, 2)),
        "reverse_order_path": ("reverse", (False, "1", 2)),
        "reverse_order_visits": ("reverse", (False, "1", 2)),
    }
    report = {}
    baselines = mutants = 0
    for name, (fault, expected) in rules.items():
        x, y = witnesses[name]
        actual = compare(store.catalog[x], store.catalog[y], trace=True)
        change = compare(store.catalog[x], store.catalog[y], fault=fault, trace=True)
        baselines += 1
        mutants += 1
        require(actual.signature() == predict(x, y)[1], f"witness baseline {name}")
        require(change.signature() == expected, f"witness mutant {name}: {change}")
        classification = ("result failure" if change.decision != actual.decision else
                          "trace only" if change.signature() != actual.signature() else
                          "outer pending state differs; observed result and visit trace unchanged")
        if fault == "drop_outer":
            require(change.outer_siblings_dropped == (1 if name == "drop_outer" else 0),
                    f"bad outer-sibling control {name}")
            require(change.trace == actual.trace, f"unexpected visit trace change {name}")
        report[name] = {"words": [x, y], "classification": classification,
                        "baseline": actual.report(), "mutation": change.report()}

    visited = set()
    records = []
    for cursor, (x, y) in enumerate(witnesses["reuse_ordered_visited"]):
        actual = compare(store.catalog[x], store.catalog[y], trace=True)
        change = compare(store.catalog[x], store.catalog[y], persistent=visited, trace=True)
        baselines += 1
        mutants += 1
        require(actual.signature() == predict(x, y)[1], "fresh set witness baseline")
        expected = (True, None, 1) if cursor == 2 else actual.signature()
        require(change.signature() == expected, "sticky visited witness mutant")
        records.append({"words": [x, y], "baseline": actual.report(),
                        "mutation": change.report()})
    report["reuse_ordered_visited"] = {"classification": "result failure on the repeated ordered pair",
                                       "ordered_calls": records}

    x, y = witnesses["last_leaf"]
    baseline = compare(store.catalog[x], store.catalog[y], trace=True)
    baselines += 1
    require(baseline.signature() == predict(x, y)[1] == (False, "111", 7),
            "last-leaf witness mismatch")
    require([e["path"] for e in baseline.trace] == ["", "0", "1", "10", "11", "110", "111"],
            "last-leaf witness path sequence")
    report["last_leaf"] = {"words": [x, y], "baseline": baseline.report()}
    return {"baseline_calls": baselines, "mutation_calls": mutants, "witnesses": report}


def run(pin_inputs):
    soft_memory, hard_memory = resource.getrlimit(resource.RLIMIT_AS)
    require(0 < soft_memory <= MAX_MEMORY and 0 < hard_memory <= MAX_MEMORY,
            "run with a virtual-memory ceiling of at most 1048576 KiB")
    fixture = json.loads((OUT / "FIXTURES.json").read_text(encoding="utf-8"))
    require(fixture["word_width"] == WORD_WIDTH and set(fixture["alphabet"]) == {"A", "B"},
            "this check covers precisely the documented binary alphabet and eight-leaf shape")
    verify_inputs(pin_inputs, fixture)
    leaves = verify_documented_leaves(fixture)
    print("documented leaves verified:", leaves["A"]["folded_summary"], flush=True)
    words = [format(i, "08b").translate(str.maketrans("01", "AB")) for i in range(NWORDS)]
    results = {}
    previous = None
    with (OUT / "PAIRS.tsv.gz").open("wb") as sink:
        with gzip.GzipFile(filename="", fileobj=sink, mode="wb", mtime=0) as compressed:
            with io.TextIOWrapper(compressed, encoding="utf-8", newline="\n") as writer:
                writer.write("store\tleft_id\tright_id\tequal\tfirst_mismatch_path\tvisits\n")
                for label in ("F", "R"):
                    store = Store()
                    roots = store.build(label, fixture, words)
                    inventory = store.inventory()
                    signatures, primary = check_roots(label, roots, words, writer)
                    if previous is not None:
                        require(previous == signatures, "insertion-order sensitivity")
                    previous = signatures
                    controls = check_mutations(store, fixture)
                    results[label] = {"store": inventory, "direct_root_pairs": primary,
                                      "separate_witness_calls": controls}
                    print(f"{label}: nodes={inventory['nodes_total']}; requests="
                          f"{inventory['requests_total_excluding_initial_builtin']}; shadow_lookup_calls="
                          f"{inventory['shadow_lookup_only']['equality_calls_total']}; "
                          f"shadow_lookup_visits={inventory['shadow_lookup_only']['visits_total']}; "
                          f"direct_calls={primary['equality_calls_total']}; direct_visits="
                          f"{primary['visits_total']}; witnesses baseline={controls['baseline_calls']} "
                          f"mutant={controls['mutation_calls']}", flush=True)

    summary = {
        "status": "PASS (bounded Python shadow; author evidence only)",
        "loom_public_commit": PIN,
        "documented_leaves": leaves,
        "caps_exclusive_for_capped_status": {
            "fresh_store_nodes": MAX_NODES, "construction_requests_per_store": MAX_REQUESTS,
            "visits_per_equality_call": MAX_VISITS, "public_file_bytes": MAX_SOURCE_BYTES,
        },
        "address_space_limit_bytes": {"soft": soft_memory, "hard": hard_memory},
        "total_direct_root_calls": sum(row["direct_root_pairs"]["equality_calls_total"] for row in results.values()),
        "total_direct_root_visits": sum(row["direct_root_pairs"]["visits_total"] for row in results.values()),
        "across_insertion_orders_same_root_signatures": True,
        "experiments": results,
        "not_run": ["all 16 instrumented source fixture observations", "native compiler/OCaml runtime",
                    "cross-store comparisons", "cross-store or forced-noncanonical witnesses"],
    }
    (OUT / "SHARING.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"PASS direct_root_calls={summary['total_direct_root_calls']} "
          f"direct_root_visits={summary['total_direct_root_visits']}", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("public_input_snapshot", type=Path)
    args = parser.parse_args()
    try:
        run(args.public_input_snapshot)
    except CapReached as error:
        print(f"CAPPED {error}", flush=True)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
