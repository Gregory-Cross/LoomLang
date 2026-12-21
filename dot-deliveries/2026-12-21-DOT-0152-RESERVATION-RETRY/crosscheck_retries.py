"""Read back RETRIES.json using closed-form local sequence shuffles, not the author transition engine."""
import argparse
from itertools import combinations, product
import json
from pathlib import Path
import resource


KINDS = ("entry", "literal", "return", "empty_tuple", "unavailable")
BILL = {
    "entry": ("Structural Entry", (0, 0, 0, 1, 1)),
    "literal": ("Structural Literal", (0, 0, 0, 1, 1)),
    "return": ("Structural Return", (0, 0, 0, 0, 0)),
    "empty_tuple": ("Tuple", (0, 1, 0, 0, 1)),
    "unavailable": ("Arithmetic Add", None),
}


def ensure(cond, message):
    if not cond:
        raise RuntimeError(message)


def shuffle(l1, n1, l2, n2):
    for first in combinations(range(n1+n2), n1):
        yield "".join(l1 if i in first else l2 for i in range(n1+n2))


def all_words(budget, kinds):
    free = [l for l in "AB" if kinds[l] == "return"]
    if len(free) == 2:
        return list(shuffle("A", 2, "B", 2))
    if free:
        (r,) = free
        x = "B" if r == "A" else "A"
        if budget > 0 and kinds[x] != "unavailable":
            return list(shuffle(r, 2, x, 3))
        # Four-step continuations of a successful free read; one stopped read instead.
        return [word for word in shuffle(r, 2, x, 2) if not word.startswith(x*2)] + [x*2+r]

    words = []
    for w, l in ("AB", "BA"):
        if budget == 0 or kinds[w] == "unavailable":
            words += [w+w+l, w+l+w+l+l, l+w+w+l+l]
            continue
        # The winner debits; successor reads with the post-debit balance.
        fresh_l_length = 2 if kinds[l] == "unavailable" or budget == 1 else 3
        words += [w+w+suffix for suffix in shuffle(w, 1, l, fresh_l_length)]
        for prefix in (w+l+w, l+w+w):
            # Loser already read in prefix; its failed attempt comes before the whole fresh path.
            words += [prefix+suffix for suffix in shuffle(w, 1, l, fresh_l_length+1)]
    return words


def direct_signature(budget, kinds, word):
    positions = {l: [i for i, x in enumerate(word) if x == l] for l in "AB"}
    if all(kinds[l] != "return" for l in "AB"):
        # No preceding terminal state: the first attempted replacement wins.
        first = min("AB", key=lambda l: positions[l][1] if len(positions[l]) > 1 else len(word))
    else:
        first = min("AB", key=lambda l: positions[l][0 if kinds[l] == "return" else 1])
    order = first + ("B" if first == "A" else "A")
    remaining = budget
    stopped = None
    results, counts = {}, {}

    def accounting():
        return {"budget": budget, "used": budget-remaining, "remaining": remaining}

    for l in order:
        event, invoice = BILL[kinds[l]]
        if stopped is None and (invoice is None or invoice[4] > remaining):
            stopped = {
                "cause": "fuel.bound_unavailable" if invoice is None else "fuel.insufficient",
                "failed_event": event, "location": "loc-" + l,
                "invoice": None if invoice is None else dict(zip(("A", "R", "T", "W", "total"), invoice)),
                "reason": "synthetic-bound-" + l if invoice is None else None,
                "failed_operation_debit": 0, "accounting": accounting(),
            }
        if stopped is None:
            remaining -= invoice[4]
            results[l], counts[l] = {"ok_count_token": 1}, 1
        else:
            results[l], counts[l] = {"error": stopped}, 0
    meter = {
        "state": "running" if stopped is None else "stopped", "accounting": accounting(), "first_stop": stopped,
    }
    return order, {
        "results": results, "callbacks": counts, "meter_after_pair": meter,
        "tail": {"label": "C", "result": {"ok_count_token": 1} if stopped is None else {"error": stopped},
                 "callback_count": 1 if stopped is None else 0, "meter_after": meter},
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("evidence", type=Path)
    path = p.parse_args().evidence
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    ensure(0 < soft <= hard <= 1024**3, "invoke with a <=1 GiB address-space cap")
    ensure(path.stat().st_size < 8*1024**2, "CAPPED: evidence byte ceiling")
    record = json.loads(path.read_text(encoding="utf-8"))
    pairs = list(product((0, 1, 2), KINDS, KINDS))
    ensure(len(pairs) == len(record["scenarios"]), "scenario cardinality")
    n_words = n_outcomes = n_rep_steps = 0
    for (budget, a, b), s in zip(pairs, record["scenarios"], strict=True):
        kinds = {"A": a, "B": b}
        ensure(s["status"] == "CHECKED" and (s["budget"], s["A"], s["B"]) == (budget, a, b), "scenario premise")
        predicted = all_words(budget, kinds)
        ensure(len(predicted) == len(set(predicted)), "independent duplicate")
        emitted = []
        for x in s["outcomes"]:
            words = x["label_schedules"]
            witness = x["representative"]
            ensure(words and words[0] == witness["schedule"] and len(words) == x["count"], "outcome grouping")
            ensure(witness["audit"]["issues"] == {}, "representative diagnostic")
            for word in words:
                ensure(len(word) <= 10 and (set(word) == {"A", "B"}), "word scope")
                order, sig = direct_signature(budget, kinds, word)
                ensure(sig == witness["signature"] == s["serial_spec"][order], "signature/serial mismatch")
            rep_order, _ = direct_signature(budget, kinds, witness["schedule"])
            ensure(rep_order == witness["audit"]["linearization"], "representative linearization order")
            ensure(witness["schedule"] == "".join(step["who"] for step in witness["steps"]), "representative word mismatch")
            # Check callback timing independently on representative visible traces.
            authorized, issued = set(), set()
            earlier_after = None
            for st in witness["steps"] + witness["then_C"]:
                if earlier_after is not None:
                    ensure(st["before"] == earlier_after, "broken state chain")
                l, action = st["who"], st["action"]
                if action in ("read-free", "commit-debit"):
                    authorized.add(l)
                if action == "callback":
                    ensure(l in authorized and l not in issued, "callback order/count")
                    issued.add(l)
                earlier_after = st["after"]
                n_rep_steps += 1
            ensure(issued == {l for l, count in sig["callbacks"].items() if count}
                   | ({"C"} if sig["tail"]["callback_count"] else set()), "missing callback")
            emitted += words
        ensure(len(emitted) == len(predicted) == s["counts"]["histories"], "count mismatch")
        ensure(set(emitted) == set(predicted) and len(emitted) == len(set(emitted)), "labelled word set mismatch")
        n_words += len(emitted)
        n_outcomes += len(s["outcomes"])
    ensure((n_words, n_outcomes) == (936, 126), "cross-check census discrepancy")
    print(f"CHECKED {len(pairs)} scenario word sets; {n_words} labelled schedules and terminal signatures; "
          f"{n_outcomes} representative groups ({n_rep_steps} recorded step checks); AS limit {soft}/{hard}.")


if __name__ == "__main__":
    main()
