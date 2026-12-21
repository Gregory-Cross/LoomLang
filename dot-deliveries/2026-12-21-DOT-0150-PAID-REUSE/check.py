#!/usr/bin/env python3
"""Pure, bounded author models for paid tuple reuse. No repository code is run."""
import argparse
from collections import Counter
from dataclasses import dataclass
from itertools import product
import json
from pathlib import Path


MAX_RUNS, MAX_EVENTS, MAX_VALUES = 20_000, 64, 32
PRELOADS = ("none", "empty", "pair")
INPUTS = ("0", "4", "1152921504606846976")
FORMS = {"E": (), "P": ("x", "x"), "N": ((), ())}
PREFIX = "def main[x]="
CAP_IDS = (
    "preintern.empty.exact", "preintern.empty.one-less",
    "preintern.pair.exact", "preintern.pair.one-less",
    "preintern.nested.exact", "preintern.nested.one-less",
)
FIXED_PREDICTIONS = {
    CAP_IDS[0]: (2, "returned|T0|-|-|-|2,0|2,0:0:T0|-"),
    CAP_IDS[1]: (1, "fuel.insufficient|tuple|0:[]@12|0,1,0,0,1|0|1,0|-|-"),
    CAP_IDS[2]: (12, "returned|T2,N4,N4|-|-|-|12,0|12,0:0:T2,N4,N4|-"),
    CAP_IDS[3]: (11, "fuel.insufficient|tuple|0:[]@12|6,3,0,0,9|0|3,8|-|-"),
    CAP_IDS[4]: (8, "returned|T2,T0,T0|-|-|-|8,0|2,6:0:T0;3,5:0:T0;8,0:1:T2,T0,T0|-"),
    CAP_IDS[5]: (7, "fuel.insufficient|tuple|0:[]@12|2,3,0,0,5|0|3,4|2,5:0:T0;3,4:0:T0|-"),
}
MUTANTS = (
    ("free-hit", False),
    ("omit-hit-callback", False),
    ("skip-second-equal-expression", False),
    ("wrapped-before-payment", False),
    ("raw-before-payment", True),
    ("count-hit-fresh", False),
    ("rollback-children-on-parent-refusal", True),
)


class Capped(Exception):
    pass


def guard(quantity, limit, label):
    if quantity >= limit:
        raise Capped(f"{label}: reached {quantity}/{limit}")


def canned_source(form):
    if form == "x":
        return "x"
    return "tuple[" + ",".join(map(canned_source, form)) + "]"


def buckets(items):
    return dict(sorted(Counter(items).items(), key=lambda kv: str(kv[0])))


def make_fixtures(path):
    # All descriptors are inventoried as JSON bytes. Only the six selected
    # source values enter an evaluation model.
    rows = [json.loads(line) for line in path.read_text("utf-8").splitlines()]
    assert len(rows) == 115
    catalog = []
    selected = []
    for line, row in enumerate(rows, 1):
        kind = ("generator-with-source" if "source" in row else "generator") if "generator" in row else "source"
        assert "source" in row or "generator" in row, row["id"]
        catalog.append([line, row["id"], kind,
                        row["fuel"], row.get("mode", "normal"), row.get("preload", "none"),
                        row.get("entry", "main"), str(row.get("input", "4"))])
        if "preload" in row or row["id"].startswith("preintern."):
            selected.append({"line": line, "descriptor": row})
    assert len({item[1] for item in catalog}) == 115
    assert tuple(item["descriptor"]["id"] for item in selected) == CAP_IDS
    return {
        "catalog_columns": ["line", "id", "source_or_generator", "fuel", "mode", "preload", "entry", "input_decimal"],
        "catalog": catalog,
        "selected": selected,
        "generated": {
            "prefix": PREFIX,
            "expansions": {name: canned_source(form) for name, form in FORMS.items()},
            "letter_order": list(FORMS),
            "arity": 3,
            "inputs_decimal": list(INPUTS),
            "preloads": list(PRELOADS),
            "mode": "normal",
            "admission": "assumed",
        },
    }


@dataclass(frozen=True)
class Event:
    kind: str
    path: tuple | None
    offset: int | None
    invoice: tuple
    content: str | None = None
    owner: int = 0

    def site(self):
        p = "-" if self.path is None else "[" + ",".join(map(str, self.path)) + "]"
        return f"{self.owner}:{p}@{self.offset if self.offset is not None else '-'}"


@dataclass
class Plan:
    key: str
    source: str
    input_text: str
    events: list
    cumulative: list
    output: str

    @property
    def total(self):
        return self.cumulative[-1]

    def summary(self):
        return {
            "key": self.key, "source": self.source, "input_decimal": self.input_text,
            "plan": [[e.kind, e.owner, e.path, e.offset, e.invoice, e.content, c]
                     for e, c in zip(self.events, self.cumulative, strict=True)],
            "returned_content": self.output,
        }


def derive_plan(key, shape, input_text):
    # Store-free: a renderer attaches locations to a postorder blueprint.
    # It knows expression shape, not node identities, cache keys or prices
    # obtained from the subject. Tuple payload text is a free term.
    w = max(1, int(input_text).bit_length())
    events = [Event("entry", None, None, (0, 0, 0, 1, 1))]

    def emit(term, offset, path):
        if term == "x":
            events.append(Event("variable", path, offset, (0, 0, 0, 1, 1)))
            return "x", "N" + input_text, w
        cursor = offset + len("tuple[")
        parts, sources, contents = 0, [], []
        for i, child in enumerate(term):
            text, content, weight = emit(child, cursor, (*path, i))
            sources.append(text)
            contents.append(content)
            cursor += len(text) + 1
            parts += weight
        width = len(term)
        content = ",".join(["T" + str(width), *contents])
        events.append(Event("tuple", path, offset, (parts, width + 1, 0, 0, parts + width + 1), content))
        return "tuple[" + ",".join(sources) + "]", content, 1

    body, result, _ = emit(shape, len(PREFIX), ())
    events.append(Event("return", (), len(PREFIX), (0, 0, 0, 0, 0)))
    cumulative, running = [], 0
    for event in events:
        running += event.invoice[4]
        cumulative.append(running)
    return Plan(key, PREFIX + body, input_text, events, cumulative, result)


def budget_grid(plan):
    cuts = {0}
    for before, after in zip([0, *plan.cumulative[:-1]], plan.cumulative, strict=True):
        if after > before:
            cuts.update((after - 1, after, after + 1))
    return sorted(cuts)


@dataclass(frozen=True)
class Payment:
    event: Event
    prior: tuple
    after: tuple
    committed: bool


@dataclass(frozen=True)
class TupleAttempt:
    payment_index: int
    nodes_before: int
    nodes_after: int
    raw_lookups: int
    # None means the wrapped observer never ran; not a zero-delta hit.
    callback: tuple | None

    @property
    def change(self):
        return self.nodes_after - self.nodes_before


@dataclass
class Result:
    budget: int
    preload: str
    timeline: list
    attempts: list
    setup_count: int
    final_count: int
    content: str | None
    # Analytic and model each preserve everything outer observers can see.
    projection: str

    def outcome(self):
        return [self.content, self.projection.split("|")[:6]]


def projection(timeline, attempts, content):
    last = timeline[-1]
    if last.committed:
        terminal = ["returned", content, "-", "-", "-"]
    else:
        e = last.event
        terminal = ["fuel.insufficient", e.kind, e.site(), ",".join(map(str, e.invoice)), "0"]
    balances = ",".join(map(str, last.after))
    callbacks = []
    for attempt in attempts:
        if attempt.callback is not None:
            used, remaining, added, text = attempt.callback
            callbacks.append(f"{used},{remaining}:{added}:{text}")
    return "|".join([*terminal, balances, ";".join(callbacks) or "-", "-"])


def anticipate(plan, budget, preload):
    # First the complete tariff-only prefix. A separate first-occurrence
    # characterization then predicts the quantified probe observations.
    pays = []
    for e, charge_after in zip(plan.events, plan.cumulative, strict=True):
        prior = charge_after - e.invoice[4]
        if charge_after > budget:
            pays.append(Payment(e, (prior, budget-prior), (prior, budget-prior), False))
            break
        pays.append(Payment(e, (prior, budget-prior), (charge_after, budget-charge_after), True))

    initial_value = {"none": None, "empty": "T0",
                     "pair": f"T2,N{plan.input_text},N{plan.input_text}"}[preload]
    setup_count = 2 + (initial_value is not None)
    paid_tuples = [(i, p.event.content) for i, p in enumerate(pays)
                   if p.committed and p.event.kind == "tuple"]
    attempts = []
    for i, p in enumerate(pays):
        if p.event.kind != "tuple":
            continue
        earlier = {content for earlier_i, content in paid_tuples if earlier_i < i}
        before = setup_count + len(earlier - {initial_value})
        if p.committed:
            added = int(p.event.content not in earlier | {initial_value})
            attempts.append(TupleAttempt(i, before, before + added, 1, (*p.after, added, p.event.content)))
        else:
            attempts.append(TupleAttempt(i, before, before, 0, None))
    final_count = setup_count + len({v for _, v in paid_tuples} - {initial_value})
    out = plan.output if pays[-1].committed else None
    return Result(budget, preload, pays, attempts, setup_count, final_count, out, projection(pays, attempts, out))


@dataclass(frozen=True)
class Node:
    start: int
    end: int
    fields: tuple | None


def parse_subject(source):
    # Independent restricted parser, not used to render the forecast.
    assert source.isascii() and source.startswith("def main[x]=")

    def expr(index):
        if source[index:index+1] == "x":
            return Node(index, index+1, None)
        assert source.startswith("tuple[", index), (index, source)
        cursor, fields = index + 6, []
        if source[cursor] != "]":
            while True:
                child = expr(cursor)
                fields.append(child)
                cursor = child.end
                if source[cursor] == "]":
                    break
                assert source[cursor] == ","
                cursor += 1
        return Node(index, cursor+1, tuple(fields))

    top = expr(12)
    assert top.end == len(source)
    return top


class Ledger:
    def __init__(self):
        self.runs = self.max_events = self.max_values = 0

    def begin(self):
        self.runs += 1
        guard(self.runs, MAX_RUNS, "runs")

    def event_count(self, n):
        self.max_events = max(self.max_events, n)
        guard(n, MAX_EVENTS, "events/run")

    def store_count(self, n):
        self.max_values = max(self.max_values, n)
        guard(n, MAX_VALUES, "values/run")


class ContentStore:
    # Integer handles model successful content canonicalization, not OCaml
    # identity, the table's fingerprint algorithm, or host memory behavior.
    def __init__(self, ledger):
        self.ledger, self.state, self.nodes = ledger, {}, []
        self.tuple_requests = 0
        self.intern(("o", None))

    def intern(self, key):
        if key not in self.state:
            self.state[key] = len(self.nodes)
            self.nodes.append(key)
            self.ledger.store_count(len(self.nodes))
        return self.state[key]

    def tuple(self, kids):
        self.tuple_requests += 1
        return self.intern(("t", kids))

    def peek_tuple(self, kids):
        return self.state.get(("t", kids))

    def rollback(self, size):
        while len(self.nodes) > size:
            del self.state[self.nodes.pop()]

    def part(self, handle):
        kind, payload = self.nodes[handle]
        if kind != "n":
            return 1
        # Independent measurement using the binary representation.
        return len(format(payload, "b"))

    def show(self, handle):
        kind, payload = self.nodes[handle]
        if kind == "n":
            return f"N{payload}"
        if kind == "o":
            return "O"
        return ",".join([f"T{len(payload)}", *(self.show(child) for child in payload)])


class Unpaid(Exception):
    pass


def simulate(source, input_text, budget, preload, ledger, variant=None):
    ledger.begin()
    assert 0 <= budget <= 390
    store = ContentStore(ledger)
    raw_argument = store.intern(("n", int(input_text)))
    if preload == "empty":
        store.tuple(())
    elif preload == "pair":
        store.tuple((raw_argument, raw_argument))
    else:
        assert preload == "none"
    setup_count = len(store.nodes)
    top = parse_subject(source)
    # Adapter's natural call delegates to Raw, retrieving the setup input.
    argument = store.intern(("n", int(input_text)))
    assert argument == raw_argument
    used = 0
    timeline, attempts, memo = [], [], {}

    def account():
        return used, budget - used

    def payment(event, reprice=None):
        nonlocal used
        before = account()
        cost = event.invoice[-1] if reprice is None else reprice
        ok = cost <= before[1]
        if ok:
            used += cost
        timeline.append(Payment(event, before, account(), ok))
        ledger.event_count(len(timeline))
        return ok

    def structure(kind, path, offset, work):
        if not payment(Event(kind, path, offset, (0, 0, 0, work, work))):
            raise Unpaid

    def eval_tree(node, path):
        if node.fields is None:
            structure("variable", path, node.start, 1)
            return argument

        span = source[node.start:node.end]
        if variant == "skip-second-equal-expression" and span in memo:
            return memo[span]

        entry_size = len(store.nodes)
        values = tuple(eval_tree(child, (*path, position)) for position, child in enumerate(node.fields))
        a = sum(store.part(ref) for ref in values)
        r = 1 + len(values)
        text = ",".join([f"T{len(values)}", *(store.show(c) for c in values)])
        quote = Event("tuple", path, node.start, (a, r, 0, 0, a+r), text)
        size_before, count_before = len(store.nodes), store.tuple_requests
        callback = None

        def wrapped_tuple():
            nonlocal callback
            earlier = len(store.nodes)
            now = account()
            ref = store.tuple(values)
            delta = len(store.nodes) - earlier
            observed_delta = 1 if variant == "count-hit-fresh" else delta
            callback = (*now, observed_delta, store.show(ref))
            return ref

        existing = store.peek_tuple(values) if variant in ("free-hit", "omit-hit-callback") else None
        if variant == "wrapped-before-payment":
            handle = wrapped_tuple()
        if variant == "raw-before-payment":
            store.tuple(values)
        paid = payment(quote, reprice=0 if variant == "free-hit" and existing is not None else None)
        if paid:
            if variant == "omit-hit-callback" and existing is not None:
                handle = existing
            elif variant != "wrapped-before-payment":
                handle = wrapped_tuple()
        elif variant == "rollback-children-on-parent-refusal":
            store.rollback(entry_size)
        attempts.append(TupleAttempt(len(timeline)-1, size_before, len(store.nodes),
                                     store.tuple_requests-count_before, callback))
        if not paid:
            raise Unpaid
        if variant == "skip-second-equal-expression":
            memo[span] = handle
        return handle

    content = None
    try:
        structure("entry", None, None, 1)
        ref = eval_tree(top, ())
        structure("return", (), top.start, 0)
        content = store.show(ref)
    except Unpaid:
        pass
    return Result(budget, preload, timeline, attempts, setup_count, len(store.nodes), content,
                  projection(timeline, attempts, content))


def checked(actual, expected):
    assert actual == expected, (actual, expected)
    previous = (0, actual.budget)
    for p in actual.timeline:
        assert p.prior == previous
        assert sum(p.after) == actual.budget
        assert p.after[0] - p.prior[0] == (p.event.invoice[-1] if p.committed else 0)
        previous = p.after
    assert all(p.committed for p in actual.timeline[:-1])
    for a in actual.attempts:
        p = actual.timeline[a.payment_index]
        assert p.event.kind == "tuple"
        assert (a.callback is not None) == p.committed
        if a.callback is not None:
            assert a.callback[:2] == p.after
            assert a.callback[2] == a.change and a.change in (0, 1)
        else:
            assert a.change == a.raw_lookups == 0


def short_attempt(run, attempt):
    p = run.timeline[attempt.payment_index]
    e = p.event
    return {
        "event_index": attempt.payment_index, "site": e.site(), "content": e.content,
        "invoice": e.invoice, "before_and_after": [p.prior, p.after], "paid": p.committed,
        "raw_lookups": attempt.raw_lookups, "store_before": attempt.nodes_before,
        "store_after": attempt.nodes_after, "probe_callback": attempt.callback,
    }


def stopped_index(run):
    return None if run.timeline[-1].committed else len(run.timeline)-1


def take_summary(run):
    return {
        "probe": run.projection, "terminal_index": stopped_index(run),
        "setup_count": run.setup_count, "final_count": run.final_count,
        "tuple_attempts": [short_attempt(run, a) for a in run.attempts],
    }


def one_witness(plan, prior, revised):
    observable = prior.projection != revised.projection
    fields = [key for key in ("timeline", "attempts", "setup_count", "final_count", "content", "projection")
              if getattr(prior, key) != getattr(revised, key)]
    return {
        "key": plan.key, "source": plan.source, "input_decimal": plan.input_text,
        "budget": prior.budget, "preload": prior.preload, "projected_difference": observable,
        "changed_collections": fields, "control": take_summary(prior), "mutant": take_summary(revised),
    }


def mutate(corpus, ledger):
    outputs = {}
    for name, want_hidden in MUTANTS:
        first_full = first_projected = first_hidden = first_hidden_inventory = None
        starts = 0
        for plan, good in corpus:
            starts += 1
            altered = simulate(plan.source, plan.input_text, good.budget, good.preload, ledger, name)
            if altered == good:
                continue
            item = one_witness(plan, good, altered)
            if first_full is None:
                first_full = item
            if item["projected_difference"]:
                if first_projected is None:
                    first_projected = item
            else:
                if first_hidden is None:
                    first_hidden = item
                if first_hidden_inventory is None and good.final_count != altered.final_count:
                    first_hidden_inventory = item
            if first_projected is not None and (not want_hidden or first_hidden_inventory is not None):
                break
        assert first_full is not None, name
        if name == "rollback-children-on-parent-refusal":
            assert first_projected is None and first_hidden_inventory is not None and starts == len(corpus)
        else:
            assert first_projected is not None
            if want_hidden:
                assert first_hidden_inventory is not None
        outputs[name] = {
            "starts_checked": starts, "exhausted_registered_starts": starts == len(corpus),
            "first_full_difference": first_full,
            "first_probe_difference": first_projected,
            "first_hidden_difference": first_hidden,
            "first_hidden_inventory_difference": first_hidden_inventory,
        }
    return outputs


def minimal_hidden_controls(ledger):
    directed = {}
    for variant, shape, funds, inventory in (
        ("raw-before-payment", (), 1, (2, 3)),
        ("rollback-children-on-parent-refusal", ((),), 2, (3, 2)),
    ):
        p = derive_plan("directed-minimum/" + variant, shape, "0")
        good = simulate(p.source, p.input_text, funds, "none", ledger)
        checked(good, anticipate(p, funds, "none"))
        altered = simulate(p.source, p.input_text, funds, "none", ledger, variant)
        assert good.projection == altered.projection
        assert (good.final_count, altered.final_count) == inventory
        directed[variant] = one_witness(p, good, altered)
    return directed


def synthesize(fixtures):
    cfg = fixtures["generated"]
    assert cfg == {
        "prefix": PREFIX, "expansions": {k: canned_source(v) for k, v in FORMS.items()},
        "letter_order": list(FORMS), "arity": 3, "inputs_decimal": list(INPUTS),
        "preloads": list(PRELOADS), "mode": "normal", "admission": "assumed",
    }
    catalog = fixtures["catalog"]
    assert len(catalog) == len({line[1] for line in catalog}) == 115
    assert tuple(r["descriptor"]["id"] for r in fixtures["selected"]) == CAP_IDS
    assert [r[0] for r in catalog] == list(range(1, 116))
    inventory = {
        "count": len(catalog),
        "source_or_generator": buckets(r[2] for r in catalog),
        "fuel": buckets(r[3] for r in catalog),
        "mode": buckets(r[4] for r in catalog),
        "preload": buckets(r[5] for r in catalog),
        "entry": buckets(r[6] for r in catalog),
        "input_decimal": buckets(r[7] for r in catalog),
        "selected_lines": [item["line"] for item in fixtures["selected"]],
    }
    original, corpus, generated = [], [], []
    origin = {"empty": FORMS["E"], "pair": FORMS["P"], "nested": FORMS["N"]}
    ledger = Ledger()

    for row in fixtures["selected"]:
        d = row["descriptor"]
        kind, funding = d["id"].split(".")[1:]
        assert d["fuel"] == funding and d.get("entry", "main") == "main"
        assert d.get("mode", "normal") == "normal"
        input_text, preload = str(d.get("input", "4")), d["preload"]
        p = derive_plan(d["id"], origin[kind], input_text)
        assert p.source == d["source"]
        assert catalog[row["line"]-1] == [row["line"], d["id"], "source", funding, "normal", preload, "main", input_text]
        budget = p.total - int(funding == "one-less")
        expected = anticipate(p, budget, preload)
        fixed_budget, fixed_probe = FIXED_PREDICTIONS[d["id"]]
        assert (budget, expected.projection) == (fixed_budget, fixed_probe), d["id"]
        actual = simulate(p.source, input_text, budget, preload, ledger)
        checked(actual, expected)
        original.append({
            **row, "resolved": {"entry": "main", "input_decimal": input_text, "mode": "normal", "preload": preload,
                                "budget": budget},
            "prediction": {"budget": fixed_budget, "probe": fixed_probe}, "program": p.summary(), "actual": take_summary(actual),
        })
        corpus.append((p, actual))

    totals = Counter()
    by_preload = {p: Counter() for p in PRELOADS}
    stops = Counter()
    programs_per_input = Counter()
    budgets_per_input = Counter()
    for symbols in product(FORMS, repeat=3):
        group = "".join(symbols)
        shape = tuple(FORMS[s] for s in symbols)
        for input_text in INPUTS:
            key = f"{group}/{input_text}"
            p = derive_plan(key, shape, input_text)
            budget_rows = []
            programs_per_input[input_text] += 1
            for budget in budget_grid(p):
                actual = []
                for preload in PRELOADS:
                    forecast = anticipate(p, budget, preload)
                    subject = simulate(p.source, input_text, budget, preload, ledger)
                    checked(subject, forecast)
                    corpus.append((p, subject))
                    actual.append(subject)
                    k = by_preload[preload]
                    k["runs"] += 1
                    k["paid_events"] += sum(e.committed for e in subject.timeline)
                    k["positive_payments"] += sum(e.committed and e.event.invoice[-1] > 0 for e in subject.timeline)
                    k["tuple_attempts"] += len(subject.attempts)
                    k["callback_calls"] += sum(a.callback is not None for a in subject.attempts)
                    k["insertions"] += sum(a.change for a in subject.attempts)
                    k["hits"] += sum(a.callback is not None and a.change == 0 for a in subject.attempts)
                    k["refused_tuples"] += sum(a.callback is None for a in subject.attempts)
                for run in actual:
                    assert run.timeline == actual[0].timeline and run.outcome() == actual[0].outcome()
                terminal = actual[0].timeline[-1]
                name = "returned" if terminal.committed else terminal.event.kind
                stops[name] += 1
                totals["budget_points"] += 1
                totals["repeats_with_delta_difference"] += sum(
                    len({r.attempts[j].change for r in actual}) > 1 for j in range(len(actual[0].attempts)))
                totals["budget_points_with_delta_difference"] += any(
                    len({r.attempts[j].change for r in actual}) > 1 for j in range(len(actual[0].attempts)))
                budgets_per_input[input_text] += 1
                # All three independently compared equal on non-store fields.
                # Store deltas and probe presence are retained per preload.
                tuple_rows = []
                for j, one in enumerate(actual[0].attempts):
                    assert all(x.attempts[j].payment_index == one.payment_index for x in actual)
                    pay = actual[0].timeline[one.payment_index]
                    by_profile = [x.attempts[j] for x in actual]
                    tuple_rows.append([
                        one.payment_index, pay.prior, pay.after,
                        [a.change for a in by_profile],
                        [None if a.callback is None else a.callback[2] for a in by_profile],
                    ])
                budget_rows.append([budget, stopped_index(actual[0]), terminal.after, tuple_rows])
            generated.append({**p.summary(), "budget_index": budget_rows})

    assert len(generated) == 81
    assert dict(programs_per_input) == dict.fromkeys(INPUTS, 27)
    assert dict(budgets_per_input) == dict.fromkeys(INPUTS, 459)
    assert totals["budget_points"] == 1377
    assert len(corpus) == 4137
    baseline_runs = ledger.runs
    mutations = mutate(corpus, ledger)
    mutation_runs = ledger.runs-baseline_runs
    direct = minimal_hidden_controls(ledger)
    counts = {
        **totals, "programs": len(generated), "generated_runs": baseline_runs-len(original),
        "original_runs": len(original), "budget_points_by_input": dict(budgets_per_input),
        "terminal_per_budget_point": dict(stops), "by_preload_generated_only": by_preload,
        "mutation_runs": mutation_runs, "directed_minimal_control_runs": ledger.runs-baseline_runs-mutation_runs,
        "total_simulation_runs": ledger.runs,
        "greatest_events_in_any_run": ledger.max_events, "greatest_values_in_any_run": ledger.max_values,
        "caps_reached": 0,
    }
    return {
        "schema": "loom-paid-tuple-reuse-v1",
        "standing": "bounded synthetic author evidence; no native, cleanup, memory-lifetime or admission test",
        "inventory": inventory,
        "predictions": {
            "original": "prior hard-coded projections in each original row and in PREDICTIONS.md",
            "generated": "postorder tariff-only programs and first occurrence by full ordered content",
            "expected_generated_budget_points": 1377, "expected_generated_runs": 4131,
            "expected_semantic_or_debit_discrepancies": 0, "expected_mutants_rejected": len(MUTANTS),
        },
        "trace_schema": {
            "index_base": 0,
            "setup_values_by_preload": [2, 3, 3],
            "preload_order": list(PRELOADS),
            "plan_item": ["event", "owner", "path", "ASCII_byte_offset", ["A","R","T","W","total"], "tuple_content_or_null", "complete_cumulative_used"],
            "budget_index_item": ["budget", "first_unpaid_plan_index_or_null", ["terminal_used","terminal_remaining"], "attempted_tuples"],
            "attempted_tuple_item": ["plan_index", ["used_before","remaining_before"], ["used_after","remaining_after"],
                                     "actual_store_deltas_by_preload", "probe_added_by_preload_or_null_if_no_call"],
            "decode": "Reconstruct non-tuple paid balances from the plan prefix and budget. The unpaid plan row has zero debit. A null unpaid index implies returned_content. Setup plus preceding actual_store_deltas yields store counts per attempt. A non-null probe delta is exactly one logged tuple callback.",
        },
        "original": original,
        "generated": generated,
        "counts": counts,
        "discrepancies": [],
        "mutation_results": mutations,
        "directed_minimal_hidden_controls": direct,
    }


def dumps(obj):
    return json.dumps(obj, ensure_ascii=True, separators=(",", ":"))


def show_document(doc, rows_key):
    # One compact JSON line per catalog/program; no compression, binary or
    # repeated descriptor/trace structs. Trailing newline is part of the seal.
    parts = []
    for key, value in doc.items():
        if key == rows_key:
            value_text = "[\n" + ",\n".join("    " + dumps(row) for row in value) + "\n  ]"
        else:
            value_text = dumps(value)
        parts.append("  " + dumps(key) + ": " + value_text)
    return "{\n" + ",\n".join(parts) + "\n}\n"


def main():
    if not __debug__:
        raise RuntimeError("run without Python -O so assertions are active")
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="command", required=True)
    inv = sub.add_parser("inventory")
    inv.add_argument("descriptors", type=Path)
    inv.add_argument("output", type=Path)
    for operation in ("check", "verify"):
        parser = sub.add_parser(operation)
        parser.add_argument("fixtures", type=Path)
        parser.add_argument("trace", type=Path)
    args = ap.parse_args()
    if args.command == "inventory":
        fixtures = make_fixtures(args.descriptors)
        args.output.write_text(show_document(fixtures, "catalog"), "utf-8", newline="\n")
        print("inventory: 115 descriptors, 6 selected; no repository code run")
        return

    fixtures = json.loads(args.fixtures.read_text("utf-8"))
    result = synthesize(fixtures)
    document = show_document(result, "generated").encode("utf-8")
    if args.command == "check":
        args.trace.write_bytes(document)
    else:
        assert args.trace.read_bytes() == document, "trace failed byte-for-byte replay"
    print(dumps(result["counts"]))
    print("holds:", "0 baseline discrepancies,", f"{len(result['mutation_results'])} simulated variants rejected")
    for name, rec in result["mutation_results"].items():
        print(dumps({"mutation": name, "starts": rec["starts_checked"], **{
            role: None if rec[role] is None else [rec[role][key] for key in ("key", "budget", "preload")]
            for role in ("first_full_difference", "first_probe_difference", "first_hidden_difference",
                         "first_hidden_inventory_difference")
        }}))


if __name__ == "__main__":
    try:
        main()
    except Capped as error:
        raise SystemExit("CAPPED " + str(error)) from None
