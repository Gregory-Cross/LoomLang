"""0094: portable argument-set model, not a Loom compiler or evaluator.

Default: recompute and check every delivery-only fixture. --emit creates those
fixtures from the frozen original, in this script's own delivery directory.
"""

from argparse import ArgumentParser
from dataclasses import dataclass
from hashlib import sha256
from itertools import accumulate, product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ZERO = (0, 0, 0)
PINNED_NC1 = "8625f6fb148b30af3d59d5203ffc36fb36b30baaf316cbc725d1c8f9b0160eca"
MUTANTS = ("single-pop", "cross-foreign", "leave-descriptor", "used-minus-one")
PREDICTION = dict(zip(MUTANTS, (40, 72, 84, 54), strict=True))
MINIMUM = dict(zip(MUTANTS, (2, 2, 1, 1), strict=True))


def check(condition, message):
    if not condition:
        raise AssertionError(message)


@dataclass
class Run:
    # argument_set fields: (number, site, offset)
    # producer fields: (site, visit, ordinal); not owners/tickets
    arities: dict
    sets: list
    positions: list
    depth: int = 0
    used: int = 0
    fault: str | None = None

    def fail(self, reason):
        self.fault = reason
        return False

    def a1_open(self, number, site):
        """a1_runtime.c:168-177; number is activation.number."""
        k = self.arities[site]
        if k > len(self.positions) - self.used:
            return self.fail("argument set width")
        if self.depth == len(self.sets):
            return self.fail("argument set table")
        i = self.depth
        self.depth += 1
        self.sets[i] = (number, site, self.used)
        for _ in range(k):
            self.positions[self.used] = ZERO
            self.used += 1
        return True

    def pop_set(self, cleanup, plant=None):
        """178-183: cleanup flag does not change baseline writes."""
        del cleanup
        self.depth -= 1
        old = self.sets[self.depth]
        self.used = self.used - 1 if plant == "used-minus-one" else old[2]
        if plant != "leave-descriptor":
            self.sets[self.depth] = ZERO
        return self.depth, old

    def a1_close(self, number):
        """184-196 normal arm; caller has already established its top set."""
        del number
        return self.pop_set(False)

    def a1_abandon(self, number, plant=None, observe=None):
        """197-199; a bounded mutation never attempts a pop at depth zero."""
        while self.depth:
            matches = self.sets[self.depth - 1][0] == number
            if plant == "cross-foreign":
                matches = any(a[0] == number for a in self.sets[:self.depth])
            if not matches:
                break
            idx, old = self.pop_set(True, plant)
            if observe is not None:
                observe(idx, old)
            if plant == "single-pop":
                break

    def view(self):
        return self.depth, self.used, tuple(self.sets), tuple(self.positions)


def seed(history, set_count=3, position_count=6):
    """Fixture construction intentionally does not call a1_open."""
    arities = dict(enumerate((k for _, k in history), 1))
    offsets = tuple(accumulate((k for _, k in history), initial=0))
    sets = [(a, i, offsets[i-1]) for i, (a, _) in enumerate(history, 1)]
    positions = [(100+i, 1, 200+i) for i in range(position_count)]
    return Run(arities, sets + [ZERO]*(set_count-len(sets)), positions,
               len(history), offsets[-1])


def oracle(history, target, positions, set_count):
    """Independent nonmutating characterization: cut after last non-target."""
    cut = max((i for i, (a, _) in enumerate(history, 1) if a != target), default=0)
    live = history[:cut]
    full = tuple((a, i, sum(k for _, k in live[:i-1]))
                 for i, (a, _) in enumerate(live, 1))
    return cut, sum(k for _, k in live), full + (ZERO,)*(set_count-cut), positions


def difference(want, have):
    return [label for label, a, b in zip(("depth", "used", "descriptors", "positions"),
                                        want, have, strict=True) if a != b]


def census():
    alphabet = ((1, 1), (1, 2), (2, 1), (2, 2))
    counts = {mutant: 0 for mutant in MUTANTS}
    first = {}
    rows = []
    for depth in range(4):
        for history in product(alphabet, repeat=depth):
            for target in (1, 2):
                model = seed(history)
                pre = model.view()
                want = oracle(history, target, pre[3], len(model.sets))

                pops = []

                def pop_seen(index, old):
                    pops.append((index, old))
                    d, u, sets, positions = model.view()
                    check(d == index == depth - len(pops), "pop depth")
                    check(old == pre[2][index] and u == old[2], "pop offset")
                    check(sets[:d] == pre[2][:d] and all(x == ZERO for x in sets[d:]),
                          "intermediate descriptor frame")
                    check(positions == pre[3], "intermediate positions changed")

                model.a1_abandon(target, observe=pop_seen)
                check(model.view() == want, ("oracle mismatch", history, target))
                caught = {}
                for mutant in MUTANTS:
                    planted = seed(history)
                    planted.a1_abandon(target, plant=mutant)
                    changed = difference(want, planted.view())
                    if changed:
                        counts[mutant] += 1
                        caught[mutant] = changed
                        first.setdefault(mutant, dict(history=history, target=target,
                                                     before=pre, expected=want,
                                                     planted=planted.view(),
                                                     differences=changed))
                rows.append(dict(history=history, target=target, depth=want[0],
                                 used=want[1], vacated_descending=pops,
                                 caught=caught))
    check(len(rows) == 170 and len(first) == len(MUTANTS), "census size/minima")
    check(counts == PREDICTION, ("mutation counts", counts))
    check({p: len(v["history"]) for p, v in first.items()} == MINIMUM,
          ("minimality", first))
    return rows, counts, first


def trace(foreign):
    # These are synthetic numeric tags, not claims about emitted node indices.
    labels = {10: "d0.n0", 11: "d0.n1", 12: "d0.n2",
              13: "d0.n3", 14: "d0.n4", 20: "foreign.call"}
    arities = {10: 2, 11: 1, 12: 1, 20: 1}
    number, shift = (2, 1) if foreign else (1, 0)
    r = Run(arities, [ZERO]*3, [(100+i, 9, 900+i) for i in range(5)])
    rows = []

    def record(action, who, site=None, cleared=None):
        rows.append(dict(action=action, activation=who,
                         site=labels.get(site), tag=site, arity=arities.get(site),
                         depth=r.depth, used=r.used, offsets=[x[2] for x in r.sets[:r.depth]],
                         active=[dict(number=a, site=labels[s], tag=s, arity=arities[s], offset=o)
                                 for a, s, o in r.sets[:r.depth]],
                         physical_descriptors=list(r.sets), physical_positions=list(r.positions),
                         vacated=(None if cleared is None else
                                  dict(index=cleared[0], prior=cleared[1],
                                       current=r.sets[cleared[0]]))))

    if foreign:
        check(r.a1_open(1, 20), "foreign open")
        r.positions[0] = (20, 1, 1)  # foreign sentinel, not real NC1
        record("older foreign set seeded", 1, 20)
    check(r.a1_open(number, 10), "outer open")
    check(r.positions[shift:shift+2] == [ZERO, ZERO], "outer position zeroing")
    record("open outer", number, 10)
    check(r.a1_open(number, 11), "left open")
    record("open left nested call", number, 11)
    r.positions[shift+2] = (13, 1, 2)
    record("supply left input producer", number, 11)
    r.positions[shift] = (11, 1, 3)
    record("supply call producer for outer position one", number, 11)
    # Normal close ignores its activation argument. Label a callee-prologue
    # close here as a conditional illustration, not proven generated placement.
    old = r.a1_close(number+1)
    check(old == (shift+1, (number, 11, shift+2)), "normal close descriptor")
    check(r.sets[shift+1] == ZERO and (r.depth, r.used) == (shift+1, shift+2),
          "normal close depth/used/cleared")
    check(r.positions[shift+2] == (13, 1, 2), "normal close touched position bytes")
    record("normal close left (illustrative callee prologue)", number+1, 11, old)
    check(r.a1_open(number, 12), "right open")
    check(r.positions[shift+2] == ZERO, "reopen reinitializes reused slot")
    record("open right nested call", number, 12)
    r.positions[shift+2] = (14, 1, 5)
    record("pre-abandon after conditional right-call stop", number, 12)
    positions = tuple(r.positions)

    def observed_pop(index, old):
        check(tuple(r.positions) == positions, "abandon changed positions")
        record("abandon pop", number, old[1], (index, old))

    r.a1_abandon(number, observe=observed_pop)
    record("post-abandon", number, 12)
    surviving = [(1, 20, 0)] if foreign else []
    check(r.view() == (shift, shift, tuple(surviving + [ZERO]*(3-shift)), positions),
          "trace post state")
    return rows


def capacity():
    # One width-one descriptor is already live. Demand another two positions.
    tests = (
        ("exact remaining", 2, 3, None),
        ("width alone", 2, 2, "argument set width"),
        ("table alone", 1, 3, "argument set table"),
        ("both, width first", 1, 2, "argument set width"),
    )
    out = []
    for label, table, slots, why in tests:
        r = seed(((1, 1),), table, slots)
        r.arities[2] = 2
        before = r.view()
        ok = r.a1_open(1, 2)
        expected = before if why else (2, 3, (before[2][0], (1, 2, 1)),
                                       (before[3][0], ZERO, ZERO))
        check(ok == (why is None) and r.fault == why and r.view() == expected, label)
        out.append(dict(case=label, activation=1, site=2, arity=2, set_count=table,
                        position_count=slots, before=before, after=r.view(), fault=r.fault))
    return out


def fixture():
    src = (HERE / "NC1.original.json").read_bytes()
    check(sha256(src).hexdigest() == PINNED_NC1, "NC1 original does not match public pin")
    token = b'"grant":{"C":0,"W":6}'
    check(src.count(token) == 1, "NC1 unique exact patch site")
    candidate = src.replace(token, b'"grant":{"C":0,"W":5}', 1)
    diff = [i for i, (a, b) in enumerate(zip(src, candidate, strict=True)) if a != b]
    check(len(diff) == 1 and src[diff[0]:diff[0]+1] == b"6"
          and candidate[diff[0]:diff[0]+1] == b"5", "not a single ASCII digit edit")
    before, after = json.loads(src), json.loads(candidate)
    check(before["grant"] == {"W": 6, "C": 0} and after["grant"] == {"W": 5, "C": 0},
          "not precisely the expected grant objects")
    before["grant"]["W"] = 5
    check(before == after, "structural change outside grant.W")
    check(src.endswith(b"\n") == candidate.endswith(b"\n"), "trailing LF mismatch")
    return candidate, dict(path="/grant/W", before=6, after=5, changed_byte_offset=diff[0],
                           original_bytes=len(src), original_sha256=sha256(src).hexdigest(),
                           candidate_bytes=len(candidate),
                           candidate_sha256=sha256(candidate).hexdigest())


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--emit", action="store_true",
                   help="write derived, delivery-only fixtures after successful checks")
    a = p.parse_args()
    candidate, patch = fixture()
    rows, counts, minima = census()
    caps, two, foreign = capacity(), trace(False), trace(True)
    summary = dict(scope="abstract source model; not a compiler run",
                   inputs=patch, cases=len(rows), healthy_oracle_matches=len(rows),
                   plants_caught=counts, minimal_separators=minima, capacity=caps,
                   conditional_nc1_trace=two, synthetic_foreign_trace=foreign)
    expected = {
        "NC1.W5.candidate.json": candidate,
        "NC1.structural-diff.json": (json.dumps(patch, indent=2)+"\n").encode("utf-8"),
        "MODEL-WITNESS.json": (json.dumps(summary, indent=2)+"\n").encode("utf-8"),
        "STACK-PAIRS.jsonl": "".join(json.dumps(row, separators=(",", ":"))+"\n"
                                   for row in rows).encode("utf-8"),
    }
    for name, data in expected.items():
        path = HERE / name
        if a.emit:
            path.write_bytes(data)
        check(path.read_bytes() == data, f"replay mismatch: {name}")
    print(json.dumps(dict(healthy=f"{len(rows)}/{len(rows)}",
                          mutations=counts, minimum_depth=MINIMUM,
                          capacity=f"{len(caps)}/{len(caps)}",
                          trace_rows=dict(nc1=len(two), foreign=len(foreign)),
                          fixture=patch), sort_keys=True))


if __name__ == "__main__":
    main()
