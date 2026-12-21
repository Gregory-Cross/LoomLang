"""Check the finite tuple invoice experiment with a standalone serial model."""
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
import json
from math import comb
from pathlib import Path
import resource
import sys


CAP = 1 << 30
LABELS = ("0", "H", "none", "E", "D")
ARITIES = (0, 1, 2, 3)
OFFSETS = (-1, 0, 1)
TUPLE_ROW = ("Field_sum", "Width_plus_one", "Zero", "Zero")
COLUMNS = ("A", "R", "T", "W")


@dataclass(frozen=True)
class Node:
    kind: str
    natural: int | None = None
    children: tuple = ()


def read_json(name, cap):
    with Path(name).open("rb") as stream:
        raw = stream.read(cap+1)
    if len(raw) > cap:
        print(f"CAPPED: {name} exceeds {cap} input bytes")
        raise SystemExit(2)
    return raw, json.loads(raw)


def fixture():
    _, spec = read_json("FIXTURES.json", 4096)
    assert tuple(spec["ordered_alphabet"]) == LABELS
    assert tuple(spec["arities"]) == ARITIES and tuple(spec["budget_offsets"]) == OFFSETS
    assert set(spec["nodes"]) == set(LABELS)
    nodes = {}
    for name in LABELS:
        row = spec["nodes"][name]
        kind = row["kind"]
        if kind == "natural":
            assert name in ("0", "H") and row["decimal"].isascii() and row["decimal"].isdigit()
            assert len(row["decimal"]) <= 20
            node = Node(kind, natural=int(row["decimal"]))
        elif kind == "builtin_none":
            assert name == "none"
            node = Node(kind)
        elif kind == "tuple":
            assert name in ("E", "D")
            assert row["fields"] == ([] if name == "E" else ["H", "H", "E"])
            node = Node(kind, children=tuple(nodes[child] for child in row["fields"]))
        else:
            raise AssertionError(f"unknown fixture kind {kind}")
        nodes[name] = node
    assert nodes["0"].natural == 0 and nodes["H"].natural == (1 << 60)
    assert nodes["none"].kind == "builtin_none"
    assert not nodes["E"].children
    assert nodes["D"].children[0] is nodes["D"].children[1] is nodes["H"]
    assert nodes["D"].children[2] is nodes["E"]
    return nodes


def natural_part(value):
    natural = value.natural if value.kind == "natural" else None
    return 1 if natural is None else max(1, natural.bit_length())


def price(width, field_sum):
    components = {"Field_sum": field_sum, "Width_plus_one": width + 1, "Zero": 0}
    invoice = dict(zip(COLUMNS, (components[field] for field in TUPLE_ROW), strict=True))
    invoice["total"] = sum(invoice.values())
    return invoice


def quote(fields):
    assert len(fields) <= 3
    width, field_sum = 0, 0
    parts = []
    for node in fields:
        amount = natural_part(node)
        width += 1
        field_sum += amount
        parts.append(amount)
    return price(width, field_sum), parts


class SerialMeter:
    """Only the fresh, single-request Known bill lane; no actual store or CAS."""

    def __init__(self, budget):
        assert budget >= 0
        self.balance = dict(budget=budget, used=0, remaining=budget)
        self.requests = 0
        self.stop = None

    def pay(self, at, bill, build):
        assert self.requests == 0
        self.requests += 1
        cost = bill["invoice"]["total"]
        if cost > self.balance["remaining"]:
            self.stop = dict(cause="fuel.insufficient", invoice=bill["invoice"],
                             failed_event=bill["event"], at=at, failed_operation_debit=0,
                             accounting=self.balance.copy())
            return "Error", None
        if cost:
            next_balance = self.balance.copy()
            next_balance["used"] += cost
            next_balance["remaining"] -= cost
            self.balance = next_balance
        return "Ok", build(bill)


def model_trial(site, invoice, budget, offset):
    meter = SerialMeter(budget)
    callback_receipts = []

    def counted(bill):
        assert not callback_receipts
        callback_receipts.append((meter.balance.copy(), bill))
        return "counted"

    result, returned = meter.pay(site, {"event":"Tuple","invoice":invoice}, counted)
    sample, bill_seen = callback_receipts[0] if callback_receipts else (None, None)
    return dict(offset=offset, initial_budget=budget, result=result, accounting=meter.balance,
                request_count=meter.requests, callback_count=len(callback_receipts),
                callback_accounting=sample, callback_bill=bill_seen, returned=returned,
                stop=meter.stop)


def mutants(names, nodes, parts):
    width = len(names)
    billable_unique = sum(natural_part(nodes[name]) for name in dict.fromkeys(names))
    d_immediate_parts = sum(natural_part(v) for v in nodes["D"].children)
    flattened_arg = sum(d_immediate_parts if name == "D" else part
                        for name, part in zip(names, parts, strict=True))  # A only
    no_zero_floor = sum(0 if name == "0" else part for name, part in zip(names, parts, strict=True))
    correct_a = sum(parts)
    return {
        "deduplicate_equal_fields_in_A": price(width, billable_unique),
        "flatten_D_one_level_in_A": price(width, flattened_arg),
        "price_zero_natural_at_zero": price(width, no_zero_floor),
        "drop_result_header": dict(A=correct_a, R=width, T=0, W=0, total=correct_a+width),
        "empty_tuple_free": price(width, correct_a) if width else dict(A=0, R=0, T=0, W=0, total=0),
    }


def write_census(path, headline, quotes, comparisons, histogram, mutation_controls):
    def compact(record):
        return json.dumps(record, ensure_ascii=False, separators=(",", ":"))

    with path.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(compact(headline)[:-1])
        for key, rows in (("histogram", histogram), ("mutation_controls", mutation_controls),
                          ("quotes", quotes), ("comparisons", comparisons)):
            stream.write(',\n"' + key + '":[\n')
            stream.write(",\n".join(compact(row) for row in rows))
            stream.write("\n]")
        stream.write("}\n")


def main():
    assert __debug__, "assertions required"
    assert resource.getrlimit(resource.RLIMIT_AS) == (CAP, CAP)
    nodes = fixture()
    ledger_raw, ledger = read_json("PREDICTIONS.json", 262144)
    assert ledger["kind"] == "predicted_only_not_run"
    assert ledger["quote_count"] == 156 and ledger["payment_expectation_count"] == 468
    assert len(ledger["rows"]) == 156
    names_list = [names for width in ARITIES for names in product(LABELS, repeat=width)]
    ids = {names: f"s{i:03}" for i, names in enumerate(names_list, 1)}
    assert len(names_list) == len(ids) == 156

    quotes, comparisons = [], []
    histogram = Counter()
    groups = {}
    total_invoices = {}
    first_mutations = {}
    mutation_differences = Counter()
    mutation_checks = 0
    for names, predicted in zip(names_list, ledger["rows"], strict=True):
        site = ids[names]
        assert predicted["site"] == site and predicted["fields"] == list(names)
        fields = tuple(nodes[name] for name in names)
        actual, parts = quote(fields)
        assert set(actual) == {"A", "R", "T", "W", "total"}
        assert all(type(cost) is int and cost >= 0 for cost in actual.values())
        assert actual["total"] > 0 and actual["total"] == sum(actual[x] for x in COLUMNS)
        assert predicted["invoice"] == actual, (site, predicted["invoice"], actual)
        quotes.append(dict(site=site, fields=names, field_parts=parts, estimate="Known",
                           event="Tuple", predicted=predicted["invoice"], observed=actual,
                           components_equal=True, reverse_site=ids[names[::-1]]))
        n, h = len(names), names.count("H")
        histogram[n, h] += 1
        assert groups.setdefault((n, h), actual) == actual
        assert total_invoices.setdefault(actual["total"], actual) == actual

        assert [x["offset"] for x in predicted["thresholds"]] == list(OFFSETS)
        for expectation in predicted["thresholds"]:
            offset = expectation["offset"]
            budget = predicted["invoice"]["total"] + offset
            assert expectation["initial_budget"] == budget
            observation = model_trial(site, actual, budget, offset)
            assert observation == expectation, (site, offset, expectation, observation)
            account = observation["accounting"]
            assert account["used"] >= 0 and account["remaining"] >= 0
            assert account["used"] + account["remaining"] == account["budget"] == budget
            assert observation["request_count"] == 1
            if observation["result"] == "Error":
                assert account["used"] == 0 and account["remaining"] == budget
                assert observation["callback_count"] == 0 and observation["callback_accounting"] is None
                assert observation["stop"]["failed_operation_debit"] == 0
                assert observation["stop"]["invoice"] == actual
            else:
                assert account["used"] == actual["total"]
                assert observation["stop"] is None
                assert observation["callback_count"] == 1
                assert observation["callback_accounting"] == account
                assert observation["callback_bill"] == {"event":"Tuple","invoice":actual}
            comparisons.append(dict(site=site, offset=offset, equal=True, observed=observation))

        for name, wrong in mutants(names, nodes, parts).items():
            mutation_checks += 1
            if actual != wrong:
                mutation_differences[name] += 1
                first_mutations.setdefault(name, dict(
                    mutation=name, site=site, fields=names, original=actual,
                    mutated=wrong, separating_budget=min(actual["total"], wrong["total"])))

    assert len(quotes) == 156 and len(comparisons) == 468
    lookup = {item["site"]: item["observed"] for item in quotes}
    reversal_matches = 0
    for row in quotes:
        assert row["observed"] == lookup[row["reverse_site"]]
        row["reversal_equal_price"] = True
        reversal_matches += 1
    assert reversal_matches == 156
    palindromes = sum(row["site"] == row["reverse_site"] for row in quotes)
    assert palindromes == 36
    assert len(total_invoices) == 10 and len(groups) == 10
    assert sum(tuple(row["fields"]).count("D") >= 2 for row in quotes) == 14

    hist_rows = []
    for (n, h), count in sorted(histogram.items()):
        assert count == comb(n, h) * 4**(n-h)
        hist_rows.append(dict(field_count=n, H_count=h, lists=count, invoice=groups[n,h]))

    distinct = dict(deduplicate_equal_fields_in_A=70, flatten_D_one_level_in_A=71,
                    price_zero_natural_at_zero=71, drop_result_header=156, empty_tuple_free=1)
    assert mutation_checks == 780 and dict(mutation_differences) == distinct
    witnesses = dict(deduplicate_equal_fields_in_A=("0", "0"), flatten_D_one_level_in_A=("D",),
                     price_zero_natural_at_zero=("0",), drop_result_header=(), empty_tuple_free=())
    for name, witness in witnesses.items():
        assert first_mutations[name]["fields"] == witness
        first_mutations[name]["different_quotes"] = mutation_differences[name]

    outcomes = Counter(row["observed"]["result"] for row in comparisons)
    paid = sum(row["observed"]["callback_count"] for row in comparisons)
    assert outcomes == {"Ok": 312, "Error": 156} and paid == 312
    assert sum(row["observed"]["request_count"] for row in comparisons) == 468
    headline = dict(
        verdict="PASS", scope="bounded author serial functional model; no compiler or evaluator run",
        prediction_sha256=sha256(ledger_raw).hexdigest(), RLIMIT_AS_soft_and_hard_bytes=CAP,
        quote_count=len(quotes), payment_comparison_count=len(comparisons),
        paid=outcomes["Ok"], unpaid=outcomes["Error"], total_counting_callbacks=paid,
        reversal_price_checks=reversal_matches, reversal_fixed_points=palindromes,
        repeated_D_quotes=14, distinct_totals=len(total_invoices),
        equal_total_different_components_pairs=0, mutation_quote_comparisons=mutation_checks,
        reached_cap=False)
    write_census(Path("TUPLES.json"), headline, quotes, comparisons, hist_rows, first_mutations.values())
    print(json.dumps(headline, sort_keys=True))
    print("Threshold comparison details in TUPLES.json; exact, no failed debit and conservation checked.")


if __name__ == "__main__":
    assert len(sys.argv) == 1
    main()
