#!/usr/bin/env python3
"""Card 0102. Two bounded desk models; no imported repo code or process launch."""
import argparse
from collections import Counter, defaultdict
import hashlib
from itertools import product
import json
from pathlib import Path
import resource

PIN = "928720a550f0a51cc93b88a417163b16562f5a94"
INPUTS = {
    "compiler/m2/OPEN-ITEM.md": "6dd02d0e167de95d2534a2247dbdbd729f95121342b3bd5f02785bde6e9fad0a",
    "compiler/m2/development/a1_charge.c": "399806b1d05fb25e19c4004a57db9bcf2fab465eee3f8056bb1dcc1ca97c2f6f",
    "compiler/m2/development/a1_charge.py": "09d6b0ed17c310b411d852f1bdf2e8bd3e176da3cac5a6f9343385604e290251",
    "compiler/m2/runtime/a1_nat.c": "a7b07880d2c5f7db76d2a85bab48f07f25325869a2ee5259df676060c84a643f",
    "compiler/m2/runtime/a1_nat.h": "381afb5213319da6090d0dc65baa7988ee2bcf5b3c591bef2bfc3575182b323a",
}
MATRIX_CAP = 480
ENUM_CAP = 2048
FILE_CAP = 524288
SEQ_CAP = 12
LEN_CAP = 3
MEM = 1 << 30
FIELDS = (
    "adapter_quote", "size_payload_calls", "adapter_size", "adapter_reads",
    "first_outcome", "stop", "work_hold", "full_hold", "released", "debit",
    "final_balance", "published_prefix", "committed", "latest_before",
    "outstanding_at_interrupt", "hold_after", "possible_widths", "deficit_image",
    "minimum_deficit", "construction_status_on_work", "work_deficit_on_refusal",
    "construction_deficit", "free_at_interrupt", "staged", "return",
)
MATRIX_FIELDS = (
    "label", "grant", "D_fixture_only", "C_adapter_stdout", "size_payload_calls",
    "first_outcome", "stop", "work_hold", "full_hold", "released", "debit",
    "final_balance", "published_prefix", "outstanding_at_interrupt", "hold_after",
    "possible_widths", "deficit_image", "minimum_deficit",
    "construction_status_on_work", "work_deficit_on_refusal",
    "construction_deficit", "free_at_interrupt", "staged", "return",
)
PACKET = Path(__file__).resolve().parent


class CapReached(Exception):
    pass


def need(ok, relation):
    if not ok:
        raise ValueError(relation)


def bounded_read(path, max_bytes):
    with path.open("rb") as f:
        data = f.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise CapReached(str(path.name) + " byte cap")
    return data


def no_dups(pairs):
    obj = {}
    for key, val in pairs:
        need(key not in obj, "duplicate JSON field " + key)
        obj[key] = val
    return obj


def decode(raw):
    def refusal(_):
        raise ValueError("noninteger JSON number")
    return json.loads(raw, object_pairs_hook=no_dups,
                      parse_float=refusal, parse_constant=refusal)


def typed(a, b):
    if type(a) is not type(b):
        return False
    if type(a) is list:
        return len(a) == len(b) and all(typed(x, y) for x, y in zip(a, b))
    if type(a) is dict:
        return a.keys() == b.keys() and all(typed(a[k], b[k]) for k in a)
    return a == b


def math_width(n):
    return len(format(n, "b"))


def math_result(op, x, y):
    return x + y if op == "Add" else max(0, x - y)


def extrema(a):
    return (0 if a == 1 else 1 << (a - 1)), (1 << a) - 1


def math_quote(op, a, b):
    p0, p1 = extrema(a)
    q0, q1 = extrema(b)
    if op == "Add":
        low, high = p0 + q0, p1 + q1
        reserve = max(a, b) + 1
        interval = 0
    else:
        low, high = max(0, p0 - q1), max(0, p1 - q0)
        reserve = a
        interval = int(a - b < 2)  # representation flag, not mathematical cardinality
    work = a + b + reserve + 2 * (max(a, b) + 1) + 4 * math_width(2 * (a + b + 2))
    return [work, math_width(low), math_width(high), interval]


def math_encoded(op, pair, interval):
    low, high = pair
    size = high - low + 1
    body = [low] if size == 1 else [low, high]
    if op == "Add":
        need(size <= 2, "Add image not representable by two endpoints")
        return body
    return {"interval" if size > 1 and interval else "set": body}


def math_model(op, x, y, grant, interrupt, prefix, prior, latest, site):
    # Derives the width range from operand extrema and actual width via integer
    # value only after funding. D used to generate the grant is not passed in.
    a, b = math_width(x), math_width(y)
    have_w, have_c = grant
    q = math_quote(op, a, b)
    work, lo, hi, interval = q
    common = dict(adapter_quote=q, size_payload_calls=0, adapter_size=0, adapter_reads=0,
                  first_outcome=None, stop=None, work_hold=None, full_hold=None,
                  released=None, debit=[0, 0], final_balance=list(grant),
                  published_prefix=list(prefix), committed=list(prior),
                  latest_before=list(latest), outstanding_at_interrupt=None, hold_after=[0, 0],
                  possible_widths=None, deficit_image=None, minimum_deficit=None,
                  construction_status_on_work=None, work_deficit_on_refusal=None,
                  construction_deficit=None, free_at_interrupt=None, staged=None)
    common["return"] = None
    if have_w < work:
        endpoints = [max(0, lo - have_c), max(0, hi - have_c)]
        certainty = "short" if have_c < lo else "undetermined" if have_c < hi else "sufficient"
        common.update(
            first_outcome="WorkRefusalBeforeSize" if op == "Add" else "WorkCheck",
            stop="work", possible_widths=math_encoded(op, [lo, hi], interval),
            deficit_image=math_encoded(op, endpoints, interval),
            minimum_deficit=endpoints[0], construction_status_on_work=certainty,
            work_deficit_on_refusal=work - have_w)
        return common

    value = math_result(op, x, y)
    size = math_width(value)
    common.update(size_payload_calls=1, adapter_size=size, adapter_reads=a + b,
                  work_hold=[work, 0])
    if have_c < size:
        common.update(first_outcome="ConstructionRefusalAfterSize" if op == "Add"
                      else "ConstructionCheck", stop="construction",
                      released=[work, 0], construction_deficit=size - have_c)
        return common

    needed = [work, size]
    remaining = [have_w - work, have_c - size]
    common.update(full_hold=needed, staged="nat:" + str(value))
    if interrupt:
        common.update(first_outcome="StagedBeforeCommit", stop="fixture-interrupt",
                      released=needed, outstanding_at_interrupt=needed,
                      free_at_interrupt=remaining)
        return common
    common.update(first_outcome="Committed" if op == "Add" else "Commit",
                  debit=needed, final_balance=remaining, published_prefix=[*prefix, site],
                  committed=[prior[0] + work, prior[1] + size])
    common["return"] = value
    return common


def source_quote(op, a, b, mutation=None):
    m = max(a, b)
    t = 2 * (a + b + 2)
    p = 0
    while t:
        t >>= 1
        p += 1
    r = m + 1 if op == "Add" else a
    if op == "Sub" and mutation == "sub-reserve-max-width":
        r = m
    work = a + b + r + 2 * (m + 1) + 4 * p
    lo, hi, flag = 1, 1, 0
    if op == "Add":
        lo, hi = (m + 1 if a == b and a > 1 else m), m + 1
    elif a > b and a - b > 1:
        lo, hi = a - 1, a
    else:
        flag = 1
        if a == b and a > 1:
            hi = a - 1
        if a > b:
            hi = a
    return [work, lo, hi, flag]


def source_scan(op, a, b, x, y):
    # N:49–68: count callbacks, only at indices of the actual operand.
    width, carry, calls = 1, 0, 0
    for pos in range(max(a, b)):
        if pos < a:
            left = (x >> pos) & 1
            calls += 1
        else:
            left = 0
        if pos < b:
            right = (y >> pos) & 1
            calls += 1
        else:
            right = 0
        if (left ^ right ^ carry) & 1:
            width = pos + 1
        carry = ((left + right + carry) >> 1 if op == "Add"
                 else int(left < right + carry))
    return (max(a, b) + carry if op == "Add" else 1 if carry else width), calls


def source_adapter(op, a, b, w, payload, mutation):
    # C:9–26, conditioned on a valid numeric quote and successful parsed payload
    # if the funded branch is reached. Payload is a separately instrumented thunk.
    quote = source_quote(op, a, b, mutation)
    size = reads = 0
    if w >= quote[0] or mutation == "size-before-work":
        rawx, rawy = payload()
        x, y = int(rawx), int(rawy)
        need(a == max(1, x.bit_length()) and b == max(1, y.bit_length()), "width premises")
        size, reads = source_scan(op, a, b, x, y)
        if mutation == "lose-one-callback":
            reads -= 1
        if mutation == "zero-width-is-zero" and (x + y == 0 if op == "Add" else x <= y):
            size = 0
    return [*quote, size, reads]


def source_domain(op, lo, hi, interval, force_range=False):
    values = [lo] if lo == hi else [lo, hi]
    return values if op == "Add" else {"interval" if interval and (lo != hi or force_range)
                                      else "set": values}


def source_attempt(op, args, grant, interrupt, prior, site, mutation):
    # P:11–59 recreated as a data-only witness, with the C adapter a pure model.
    add = op == "Add"
    w, c = grant
    a, b = [max(1, int(v).bit_length()) for v in args]
    payload_calls = 0

    def payload():
        nonlocal payload_calls
        payload_calls += 1
        return args

    adapter = source_adapter(op, a, b, w, payload, mutation)
    work, lo, hi, interval, size, _reads = adapter
    operands = ["nat:" + v for v in args]
    ev = dict(row=op, operands=operands, widths=[a, b], work_invoice=work, final_hold=[0, 0])
    if not add:
        ev.update(pre=grant)
    if w < work:
        domain_flag = interval and mutation != "interval-as-endpoints"
        low, high = max(0, lo - c), max(0, hi - c)
        expression = dict(formula="max(0,bits(x+y)-C)" if add else "max(0,bits(max(x-y,0))-C)",
                          descriptor="synthetic-0102", row=op, operands=operands, effective_c=c,
                          event=dict(definition="pilot" if add else "trial", occurrence=site, visit=1))
        if not add:
            expression.update(boundary="b", scope="root", phase="WorkCheck")
            ev.update(phase="WorkCheck", primary="work", requested_work=work,
                      requested_construction=lo if lo == hi else
                      dict(expression, formula="bits(max(x-y,0))"))
        status = "sufficient" if not high else "short" if low else "undetermined"
        if mutation == "possible-means-certain" and high:
            status = "short"
        ev.update(reached="WorkRefusalBeforeSize" if add else "WorkCheck", expression=expression,
                  work_deficit=work - w, possible_widths=source_domain(op, lo, hi, domain_flag),
                  deficit_image=source_domain(op, low, high, domain_flag,
                                             mutation == "ignore-deficit-collapse" and lo != hi),
                  minimum_deficit=low, status=status)
        return adapter, payload_calls, ev, [0, 0], "work"

    full = [work, size]
    ev.update(work_hold=[work, 0], measured_c=size, requested=full)
    if not add:
        ev.update(free_during_size=[w-work, c])
    if size > c and not (mutation == "interrupt-before-shortage" and interrupt):
        ev.update(reached="ConstructionRefusalAfterSize" if add else "ConstructionCheck",
                  released=[0, 0] if mutation == "fail-release-work" else [work, 0],
                  construction_deficit=size - c)
        if not add:
            ev.update(primary="construction", phase="ConstructionCheck", requested_work=work,
                      requested_construction=size, work_deficit=0)
        if mutation == "stage-on-short-construction":
            x, y = map(int, args)
            ev.update(staged="nat:" + str(x + y if add else max(0, x - y)))
        return adapter, payload_calls, ev, [0, 0], "construction"

    x, y = map(int, args)
    value = x + y if add else max(0, x - y)
    ev.update(full_hold=full, staged="nat:" + str(value))
    if interrupt:
        ev.update(reached="StagedBeforeCommit", phase="StagedBeforeCommit", staging="discarded",
                  released=full, outstanding=[0, 0] if mutation == "erase-outstanding" else full,
                  prior_committed=prior, free_at_interrupt=[w-work, c-size])
        return adapter, payload_calls, ev, (full if mutation == "charge-on-interrupt" else [0, 0]), "fixture-interrupt"
    ev.update(reached="Committed" if add else "Commit")
    return adapter, payload_calls, ev, full, None


def source_model(op, x, y, grant, interrupt, prefix, prior, latest, site, mutation=None):
    adapter, count, ev, debit, stop = source_attempt(op, (str(x), str(y)), grant, interrupt, prior, site, mutation)
    # P:74–90 compares modelled evidence and derives the transcript balances.
    spent = [a+b for a, b in zip(prior, debit)]
    if mutation == "reset-prior-on-stop" and stop:
        spent = debit
    free = [a-b for a, b in zip(grant, debit)]
    after = prefix + ([] if stop and mutation != "publish-stopped-site" else [site])
    witness = dict(site=site, visit=1, evidence=ev, pre=grant, prior_committed=prior,
                   latest_before=latest, prefix_before=prefix, prefix_after=after,
                   debit=debit, settled=free, committed=spent, hold_after=[0, 0])
    if stop:
        witness["stop"] = stop
    else:
        witness["return"] = int(ev["staged"][4:])
    out = dict(adapter_quote=adapter[:4], size_payload_calls=count,
               adapter_size=adapter[4], adapter_reads=adapter[5], first_outcome=ev["reached"],
               stop=stop, work_hold=ev.get("work_hold"), full_hold=ev.get("full_hold"),
               released=ev.get("released"), debit=debit, final_balance=free, published_prefix=after,
               committed=spent, latest_before=latest, outstanding_at_interrupt=ev.get("outstanding"),
               hold_after=witness["hold_after"], possible_widths=ev.get("possible_widths"),
               deficit_image=ev.get("deficit_image"), minimum_deficit=ev.get("minimum_deficit"),
               construction_status_on_work=ev.get("status"),
               work_deficit_on_refusal=ev.get("work_deficit") if stop == "work" else None,
               construction_deficit=ev.get("construction_deficit"), free_at_interrupt=ev.get("free_at_interrupt"),
               staged=ev.get("staged"))
    out["return"] = witness.get("return")
    return out, witness


def first_difference(a, b):
    need(a.keys() == set(FIELDS) and b.keys() == set(FIELDS), "incomplete normalized model")
    return next((k for k in FIELDS if not typed(a[k], b[k])), None)


def enumerated_widths():
    # Enumerate operations once. Subsequent deficit projections reuse attained D.
    bins = defaultdict(set)
    examined = 0
    for op, x, y in product(("Add", "Sub"), range(32), range(32)):
        if examined == ENUM_CAP:
            raise CapReached("width operation case cap")
        examined += 1
        a, b = map(math_width, (x, y))
        d = math_width(math_result(op, x, y))
        sd, cb = source_scan(op, a, b, x, y)
        need(sd == d and cb == a+b, "size scan vs integer width")
        bins[op, a, b].add(d)
    need(examined == ENUM_CAP and len(bins) == 50, "width enumeration population")
    rows = []
    checked = flagged = 0
    for (op, a, b), actual in sorted(bins.items()):
        work, low, high, interval = source_quote(op, a, b)
        need([work, low, high, interval] == math_quote(op, a, b), "quote/extrema")
        expect = math_encoded(op, [low, high], interval)
        need(math_encoded(op, [min(actual), max(actual)], interval) == expect and
             actual == set(range(low, high+1)), "attained contiguous domain")
        nonlisted = {}
        for c in range(8):
            checked += 1
            attained = {max(0, d-c) for d in actual}
            l, h = max(0, low-c), max(0, high-c)
            shape = source_domain(op, l, h, interval)
            need(attained == set(range(l, h+1)) and
                 typed(shape, math_encoded(op, [min(attained), max(attained)], interval)),
                 "attained deficit image")
            nonlisted[str(c)] = shape
        flagged += (op == "Sub" and interval == 1)
        rows.append([op, a, b, work, interval, sorted(actual), expect, nonlisted])
    need(checked == 400 and flagged == 19, "projection population")
    return dict(label="INFERENCE exact bounded source model versus integer enumeration",
                operation_cases=examined, width_groups=len(rows), construction_allowances=list(range(8)),
                deficit_projection_checks=checked, raw_sub_interval_flag_groups=flagged,
                columns=["op", "a", "b", "W", "raw_interval_flag", "attained_D",
                         "witness_width_encoding", "encoded_deficit_by_C"], rows=rows)


def fixture_inputs(fx):
    need(typed(fx["pairs"], [[0,0],[1,1],[2,1],[3,1],[4,1],[1,4],[7,2],[8,7],[15,1],[16,3]]) and
         typed(fx["operations"], ["Add","Sub"]) and typed(fx["w_labels"], ["W-1","W","W+1"]) and
         typed(fx["c_labels"], ["zero","D-1","D","D+1"]) and typed(fx["interrupt"], [False,True]),
         "fixture order/identity")
    for idx, (x, y) in enumerate(fx["pairs"]):
        for op in fx["operations"]:
            q = math_quote(op, math_width(x), math_width(y))
            d = math_width(math_result(op, x, y))
            for wi, ci, flag in product(range(3), range(4), fx["interrupt"]):
                label = [idx, op, fx["w_labels"][wi], fx["c_labels"][ci], flag]
                # D is used here only for grant design (and stored as fixture metadata).
                yield label, (op, x, y, [q[0]+wi-1, [0, d-1, d, d+1][ci]], flag), d


def first_args(case):
    return (*case, [], [0,0], [0,0], "op")


def fixture_rows(fx):
    rows, samples, cases = [], {}, {}
    totals = Counter()
    known = set()
    repeat = 0
    for label, inputs, d in fixture_inputs(fx):
        if len(rows) == MATRIX_CAP:
            raise CapReached("main matrix case cap")
        key = tuple(label)
        need(key not in cases, "unique fixture label")
        cases[key] = inputs
        projected_input = (label[0], label[1], *inputs[3], label[4])
        repeat += projected_input in known
        known.add(projected_input)
        expected = math_model(*first_args(inputs))
        actual, witness = source_model(*first_args(inputs))
        f = first_difference(expected, actual)
        need(f is None, "matrix " + str(label) + ": " + str(f))
        adapter = actual["adapter_quote"] + [actual["adapter_size"], actual["adapter_reads"]]
        row = dict(label=label, grant=inputs[3], D_fixture_only=d, C_adapter_stdout=adapter)
        row.update({k: actual[k] for k in MATRIX_FIELDS if k in actual})
        rows.append([row[k] for k in MATRIX_FIELDS])
        totals[actual["stop"] or "commit"] += 1
        if key in ((2,"Add","W-1","D",False), (3,"Add","W-1","D-1",False),
                   (7,"Sub","W-1","zero",False), (3,"Add","W","D-1",True),
                   (3,"Add","W","D",True), (3,"Add","W","D",False),
                   (6,"Sub","W-1","D",False)):
            samples[str(label)] = dict(label=label, C_adapter_stdout=adapter,
                                       size_payload_calls=actual["size_payload_calls"],
                                       python_comparison_fields=witness)
    need(len(rows) == MATRIX_CAP and repeat == 36 and totals == {
        "work":160, "construction":160, "fixture-interrupt":80, "commit":80}, "matrix predictions")
    d1, d2 = samples[str([2,"Add","W-1","D",False])], samples[str([3,"Add","W-1","D-1",False])]
    w1, w2 = [d["python_comparison_fields"]["evidence"] for d in (d1,d2)]
    # The expression retains the actual operand names. It is the quote/refusal
    # projection, not the whole witness, that is unchanged.
    for k in ("reached","possible_widths","deficit_image","minimum_deficit","status","work_deficit"):
        need(typed(w1[k], w2[k]), "same-width insufficient-work projection " + k)
    need(d1["C_adapter_stdout"] == d2["C_adapter_stdout"] and d1["size_payload_calls"] ==
         d2["size_payload_calls"] == 0, "same-width access gate")
    return rows, totals, repeat, samples, cases


def sequence(spec, model, mutation=None, mutated_position=None):
    balance, prior, latest, prefix = list(spec["grant"]), [0,0], [0,0], []
    need(len(balance) == 2 and all(type(n) is int and 0 <= n <= 200 for n in balance), "sequence grant")
    steps = spec["steps"]
    if len(steps) > LEN_CAP:
        raise CapReached("extra sequence step cap")
    need(steps, "nonempty sequence")
    results = []
    for i, (site, op, x, y, interrupt) in enumerate(steps, 1):
        need(op in ("Add","Sub") and type(interrupt) is bool and
             type(x) is int and type(y) is int and 0 <= x < 32 and 0 <= y < 32, "sequence fixture")
        args = (op, x, y, balance, interrupt, prefix, prior, latest, site)
        row = (math_model(*args) if model == "math" else
               source_model(*args, mutation=mutation if i == mutated_position else None)[0])
        results.append(dict(site=site, op=op, operands=[x,y], grant=balance,
                            prior_committed=prior, prefix_before=prefix, interrupt=interrupt,
                            **row))
        balance, prior, latest, prefix = [row[k] for k in
                                         ("final_balance","committed","debit","published_prefix")]
        if row["stop"]:
            need(i == len(steps), "fixture steps after stop")
    return results


def sequence_rows(fx):
    ss = fx["sequences"]
    if len(ss) > SEQ_CAP:
        raise CapReached("extra sequence cap")
    need(len(ss) == 4 and len({s["label"] for s in ss}) == 4, "sequence population")
    results = {}
    for spec in ss:
        es, acts = [sequence(spec, m) for m in ("math","source")]
        need(typed(es, acts), "predecessor model mismatch")
        last = acts[-1]
        first = acts[0]
        need(first["debit"] == [28,2] and first["published_prefix"] == ["first"] and
             [last[k] for k in ("stop","committed","final_balance","published_prefix")] ==
             spec["expected"] and last["latest_before"] == [28,2], "predecessor manual prediction")
        results[spec["label"]] = acts
    return results


def mutants(fx, cases):
    results = []
    ss = {s["label"]: s for s in fx["sequences"]}
    need(len(fx["mutations"]) == 14, "mutation population")
    for name, target, expected in fx["mutations"]:
        if len(target) == 5:
            args = first_args(cases[tuple(target)])
            exact = math_model(*args)
            changed = source_model(*args, mutation=name)[0]
        else:
            key, pos = target
            exact = sequence(ss[key], "math")[pos-1]
            changed = sequence(ss[key], "source", mutation=name, mutated_position=pos)[pos-1]
            exact = {k: exact[k] for k in FIELDS}
            changed = {k: changed[k] for k in FIELDS}
        actual = first_difference(exact, changed)
        need(actual == expected, name + ": predicted " + expected + " got " + str(actual))
        results.append(dict(mutation=name, target=target, expected_first_check=expected,
                            observed_first_check=actual, expected_field_value=exact[actual],
                            mutant_field_value=changed[actual]))
    return results


def source_seal(root):
    binds = {}
    for name, expected in INPUTS.items():
        actual = hashlib.sha256(bounded_read(root / name, FILE_CAP)).hexdigest()
        need(actual == expected, "pinned raw blob " + name)
        print(actual, " ", name, sep="")
        binds[name] = actual
    return dict(commit=PIN, inputs=binds, routing="Owner-side bindings verified separately; only public inputs shown.")


def compact(data):
    return json.dumps(data, ensure_ascii=False, separators=(",",":"))


def matrix_blob(payload):
    head = {k: v for k, v in payload.items() if k != "rows"}
    return (compact(head)[:-1] + ',"rows":[\n' +
            ",\n".join(compact(row) for row in payload["rows"]) + "\n]}\n").encode()


def data_blob(payload):
    return (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source_root", type=Path, help="directory of exact public blobs; no imports")
    p.add_argument("--generate", action="store_true", help="write only this folder's synthetic results")
    opts = p.parse_args()
    cap, _ = resource.getrlimit(resource.RLIMIT_AS)
    need(cap != resource.RLIM_INFINITY and cap <= MEM, "run at or under 1 GiB address space")
    print("address_space_limit_bytes", cap)
    public = source_seal(opts.source_root)
    fx = decode(bounded_read(PACKET / "FIXTURES.json", 32768))
    widths = enumerated_widths()
    rows, totals, repeated, samples, cases = fixture_rows(fx)
    seq = sequence_rows(fx)
    mut = mutants(fx, cases)
    body = dict(
        label="INFERENCE: hypothetical model agreement, no execution of Loom or historical comparison",
        pin=PIN, columns=MATRIX_FIELDS, C_adapter_fields=["W","lo","hi","interval_bit","size","callbacks"],
        conventions={"label":"[zero_based_pair_index, op, work_grant_label, construction_label, interrupt]",
                     "null":"absent/inapplicable in normalized result; stop=null means no stop",
                     "meaning_of_D_fixture_only":"input design, not consulted on unfunded work paths",
                     "size_payload_calls":"source model access counter, not original printed field",
                     "published_prefix":"compare.py's modelled prefix, not observed publication",
                     "outstanding_at_interrupt":"before own release, not final hold"},
        expected_and_source_matched=len(rows), outcomes=totals, repeated_numeric_positions=repeated,
        predecessor_sequences=seq, rows=rows)
    output = {"CHARGES.json": matrix_blob(body), "WIDTH-DOMAINS.json": data_blob(widths),
              "WITNESS-SAMPLES.json": data_blob({"label":"INFERENCE unexecuted synthetic comparison shapes",
                                               "samples":list(samples.values())}),
              "MUTATION-RESULTS.json": data_blob({"label":"SOURCE of portable model checks only",
                                                "results":mut}),
              "INPUT_BINDINGS.json": data_blob(public)}
    for name, data in output.items():
        if len(data) > FILE_CAP:
            raise CapReached(name + " generated byte cap")
        path = PACKET / name
        if opts.generate:
            path.write_bytes(data)
        else:
            need(bounded_read(path, FILE_CAP) == data, "sealed output bytes: " + name)

    for m in mut:
        print(m["mutation"], "rejected at", m["observed_first_check"])
    print("width-operation cases", widths["operation_cases"],
          "groups", widths["width_groups"], "deficit projections", widths["deficit_projection_checks"])
    print("main positions", len(rows), "outcomes", compact(totals), "repeated numeric positions", repeated)
    print("sequences", len(seq), "total steps", sum(map(len, seq.values())),
          "mutations", len(mut), "first relations matched")
    print("PASS portable synthetic bounds; C/native/reference NOT RUN")


if __name__ == "__main__":
    try:
        main()
    except CapReached as exc:
        raise SystemExit("CAPPED: " + str(exc)) from None
