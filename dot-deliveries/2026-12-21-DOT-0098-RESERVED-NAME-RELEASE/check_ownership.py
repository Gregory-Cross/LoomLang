"""Finite, synthetic E3 cleanup witness checker; no Loom imports or execution."""

import json
from pathlib import Path
import sys

LIMIT_BYTES = 64 * 1024
LIMIT_STEPS = 32
EXPECTED_COUNT = 22
SOURCE = "8555d1a8b7bf5e742f7666ff33a6eb8c36bbce06b113486d2c067b84c6150393"
PIN = "928720a550f0a51cc93b88a417163b16562f5a94"
SCOPE = {
    "pin": PIN,
    "start_sha256": SOURCE,
    "fixture": "AG01",
    "mode": "synthetic-development",
    "site": "d0.n0",
    "visit": 1,
    "activation": 1,
    "prefix_before": 3,
}


class Refused(ValueError):
    pass


def require(test, reason):
    if not test:
        raise Refused(reason)


def plain_object(pairs):
    record = {}
    for key, value in pairs:
        require(key not in record, "duplicate-object-key")
        record[key] = value
    return record


def parse_document(raw):
    require(len(raw) <= LIMIT_BYTES, "CAPPED byte limit")
    return json.loads(raw, object_pairs_hook=plain_object,
                      parse_constant=lambda _: require(False, "nonfinite-json"))


def exact(actual, expected):
    """JSON equality without conflating bool with int or numbers with strings."""
    if type(actual) is not type(expected):
        return False
    if type(expected) is list:
        return len(actual) == len(expected) and all(
            exact(a, b) for a, b in zip(actual, expected))
    if type(expected) is dict:
        return actual.keys() == expected.keys() and all(
            exact(actual[k], v) for k, v in expected.items())
    return actual == expected


def token(value):
    return type(value) is int and 1 <= value <= 65535


class Stream:
    def __init__(self, events):
        require(type(events) is list, "event-list")
        require(len(events) <= LIMIT_STEPS, "CAPPED step limit")
        for j, event in enumerate(events, 1):
            require(type(event) is list and 2 <= len(event) <= 6, "event-shape")
            require(exact(event[0], j), "event-ordinal")
            require(type(event[1]) is str, "event-tag")
        self.events = events
        self.pos = 0

    def next(self, tag, reason):
        require(self.peek() == tag, reason)
        event = self.events[self.pos]
        self.pos += 1
        return event[2:]

    def need(self, tag, args, reason):
        require(exact(self.next(tag, reason), args), reason)

    def peek(self):
        if self.pos == len(self.events):
            return None
        return self.events[self.pos][1]


def check(trace):
    require(type(trace) is dict and trace.keys() ==
            {"scope", "capture", "events", "claimed_disposal_return"}, "trace-schema")
    require(exact(trace["scope"], SCOPE), "scope-binding")
    require(exact(trace["capture"], "complete"), "collector-incomplete")
    e = Stream(trace["events"])
    block = key = None
    lookup = "not-reached"
    if e.peek() == "block_alloc":
        args = e.next("block_alloc", "block-allocated")
        require(len(args) == 1 and token(args[0]), "block-token")
        block = args[0]
    if e.peek() == "lookup":
        args = e.next("lookup", "lookup")
        require(block is not None and len(args) == 2, "lookup-without-block")
        lookup, key = args
        require(type(lookup) is str and lookup in
                ("hit", "reserved", "alloc-failed", "copy-failed"), "lookup-outcome")
        require(token(key) if lookup == "reserved" else key is None,
                "lookup-reservation-token")

    args = e.next("route", "route")
    require(len(args) == 1 and type(args[0]) is str, "route")
    route = args[0]
    publication = None
    disposed = None

    def block_discard():
        if block is not None:
            e.need("block_digits_clear_return", [block], "block-digit-clear")
            e.need("block_discard_return", [block], "block-discard-return")

    def forget(site, owner):
        # owner copied BEFORE source release; a post record may only use the
        # observation token, never the old pointer's value or clear contents.
        e.need("forget_before", [site, owner], "forget-before-site-or-owner")
        if owner is not None:
            e.need("key_digits_clear_return", [site, owner], "key-digit-clear")
        e.need("forget_return", [site, owner, True], "forget-return-or-slot-not-null")
        return [site, owner] if owner is not None else None

    def transport():
        args = e.next("program_transport", "program-transport")
        require(len(args) == 1 and type(args[0]) is str and
                args[0] in ("sent", "lost"), "program-transport")

    if route == "host":
        block_discard()
        disposed = forget("host593", key)
        transport()
        forget("cancel612", None)
    elif route == "cancel":
        block_discard()
        disposed = forget("cancel612", key)
    elif route == "commit":
        require(block is not None and lookup in ("hit", "reserved"), "commit-precondition")
        e.need("publish", [block, key], "publication-owner")
        publication = key
        transport()
        forget("cancel612", None)
    elif route == "work" or route == "construction":
        require(block is None and lookup == "not-reached", "early-stop-ownership")
        transport()
        forget("cancel612", None)
    else:
        raise Refused("route")
    # Final prefix and this step's fresh named publication, not total lines
    # written, and not the set of names already owned by the run.
    e.need("end", [4 if route == "commit" else 3, publication], "end-or-unexpected-event")
    require(e.peek() is None, "trailing-event")
    require(exact(trace["claimed_disposal_return"], disposed), "claimed-disposal-return")
    return disposed


def main(path):
    # Bound even malformed fixture files before decoding.
    with open(path, "rb") as source:
        doc = parse_document(source.read(LIMIT_BYTES + 1))
    require(type(doc) is dict and doc.keys() == {"format", "source_edges", "fixtures"},
            "ownership-schema")
    require(exact(doc["format"], "E3-ownership-model-1"), "ownership-version")
    cases = doc["fixtures"]
    require(type(cases) is list and len(cases) == EXPECTED_COUNT, "fixture-batch-size")
    seen = set()
    have = good = bad = differences = 0
    for row in cases:
        require(type(row) is dict and row.keys() ==
                {"id", "label", "prediction", "legacy", "source_review", "trace"}, "fixture-row")
        name = row["id"]
        require(type(name) is str and name not in seen, "fixture-id")
        seen.add(name)
        require(exact(row["label"], "SYNTHETIC"), "fixture-label")
        have = max(have, len(row["trace"]["events"]))
        try:
            disposition = check(row["trace"])
        except Refused as exc:
            actual = str(exc)
            bad += 1
        else:
            actual = "return-observed" if disposition is not None else "no-local-disposal"
            good += 1
        matches = exact(row["prediction"], actual)
        differences += not matches
        print(f"{name}\t{row['prediction']}\t{actual}\t{'PASS' if matches else 'DIFF'}")
    print(f"positives={good} negatives={bad} max_events={have} differences={differences}")
    return int(differences != 0 or good != 8 or bad != 14)


if __name__ == "__main__":
    try:
        sys.exit(main(Path(sys.argv[1]) if len(sys.argv) == 2 else
                      Path(__file__).with_name("OWNERSHIP.json")))
    except (OSError, ValueError, RecursionError, UnicodeError) as exc:
        print(f"REFUSED {exc}", file=sys.stderr)
        sys.exit(1)
