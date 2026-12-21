"""Card 0104, finite author model. Never imports or runs repository code."""
import argparse
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path

PIN = "928720a550f0a51cc93b88a417163b16562f5a94"
CUTS = (31, 32, 33, 63, 64, 65, 95, 96)
OPS = ("Add", "Sub")
PLANTS = ("A1", "A2", "A3", "A17_PAD")
OUTCOMES = ("unchanged", "changed_value", "changed_width",
            "trace_only_refusal", "calculation_failure", "other")
B = 2**32
CAP = 200
N = 1458
INPUT_CAP = 2**20
SEALS = {
    "compiler/m2/OPEN-ITEM.md": "6dd02d0e167de95d2534a2247dbdbd729f95121342b3bd5f02785bde6e9fad0a",
    "compiler/m2/runtime/a1_nat.c": "a7b07880d2c5f7db76d2a85bab48f07f25325869a2ee5259df676060c84a643f",
    "compiler/m2/runtime/a1_nat.h": "381afb5213319da6090d0dc65baa7988ee2bcf5b3c591bef2bfc3575182b323a",
    "compiler/m2/development/a1_differential.c": "ab5ffc3aa8480f06c8f1ee6fcdf8feb80f80280eab175e50d71df1bfeb14264a",
    "compiler/m2/development/a1_differential.py": "7195b49089803568c895b0430cf8cfe8a91ac0939a6db39cf9219c4c7034e0a1",
}


def need(cond, where):
    if not cond:
        raise ValueError(where)


def bounded_read(path, cap):
    with path.open("rb") as file:
        data = file.read(cap+1)
    need(len(data) <= cap, "CAPPED file: " + path.name)
    return data


def bind(root):
    observed = {}
    for path, expected in SEALS.items():
        digest = hashlib.sha256(bounded_read(root / path, INPUT_CAP)).hexdigest()
        need(digest == expected, "source seal differs: " + path)
        observed[path] = digest
    return observed


def bits(n):
    return format(n, "b")


def integer_oracle(x, y, op):
    # INFERENCE from the arithmetic and read specification. No limb operations.
    a, b = bits(x)[::-1], bits(y)[::-1]
    trace = []
    # zip_longest visits genuine bits of the left word, then the right, per column.
    for i, col in enumerate(itertools.zip_longest(a, b, fillvalue=None)):
        for pos, digit in enumerate(col, 1):
            if digit is not None:
                trace.append([pos, i, int(digit)])
    need(len(trace) <= CAP, "CAPPED integer trace")
    value = x + y if op == "Add" else max(x - y, 0)
    return len(bits(value)), value, trace


def limbs(n):
    xs = []
    while n:
        n, residue = divmod(n, B)
        xs.append(residue)
    return xs or [0]


def limb_width(xs):
    t = xs[-1]
    k = 0
    while t:
        t >>= 1
        k += 1
    return 32*(len(xs)-1) + max(1, k)


def limb(xs, i):
    return xs[i] if i < len(xs) else 0


def bit_scan(xs, ys, add, plant=None):
    # SOURCE predicate model, a1_nat.c:49–74.
    a, b = limb_width(xs), limb_width(ys)
    m = max(a, b)
    height, carry, trace = 1, 0, []
    def read(operand, pos, i):
        need(len(trace) < CAP, "CAPPED source trace")
        bit = (operand[i//32] >> (i%32)) & 1
        trace.append([pos, i, bit])
        return bit
    for i in range(m):
        l = read(xs, 1, i) if i < a else 0
        r = read(ys, 2, i) if i < b else 0
        if plant == "A17_PAD" and i >= b:
            need(len(trace) < CAP, "CAPPED padded trace")
            trace.append([2, i, 0])   # No real operand read on this branch.
        if (l ^ r ^ carry) & 1:
            height = i+1
        carry = (l+r+carry) >> 1 if add else int(l < r+carry)
    width = m+carry if add else 1 if carry else height
    return width, trace


def validate(xs, ys, trace):
    # SOURCE predicate model, a1_differential.c:5–15,22–23.
    # The reason and ordinal here are our diagnostics, not the C stdout.
    a, b = limb_width(xs), limb_width(ys)
    need(len(trace) <= CAP, "CAPPED validator trace")
    first = None
    for ordinal, (pos, i, value) in enumerate(trace):
        ex = min(i, a) + min(i, b) + int(pos == 2 and i < a)
        issues = []
        if ordinal != ex:
            issues.append("ordinal")
        if value > 1:
            issues.append("bit_range")
        if pos not in (1, 2):
            issues.append("operand")
        if i >= (a if pos == 1 else b):
            issues.append("index")
        if not issues:
            operand = xs if pos == 1 else ys
            place = 1 << (i%32)
            if value != (operand[i//32]//place)%2:
                issues.append("bit")
        if first is None and issues:
            first = {"ordinal": ordinal, "read": [pos, i, value],
                     "expected_ordinal_from_tag": ex, "checks": issues}
    return {"accepted": first is None and len(trace) == a+b,
            "count": len(trace), "expected_count": a+b,
            "count_matches": len(trace) == a+b, "first_bad": first}


def compare(xs, ys):
    if len(xs) != len(ys):
        return 1 if len(xs) > len(ys) else -1
    for a, b in zip(reversed(xs), reversed(ys)):
        if a != b:
            return 1 if a > b else -1
    return 0


def pvalue(xs):
    n = 0
    for x in reversed(xs):
        n = n*B+x
    return n


def calculate_limbs(xs, ys, width, add, plant=None):
    # SOURCE predicate model, a1_nat.c:29–40,42–48,75–115.
    count = (width-1)//32+1
    result = [0]*count             # Source reservation is zero-initialized.
    stages, ok, action = [], True, "add" if add else "positive_sub"
    if add:
        carry = 0
        if count < max(len(xs), len(ys)):
            return None, [], [], count, "add_capacity"
        for i in range(count):
            l, r, enter = limb(xs, i), limb(ys, i), carry
            carry, word = divmod(l+r+enter, B)
            result[i] = word
            if plant == "A1":
                carry = 0
            stages.append([i, l, r, enter, r, word, carry, 1])
        ok = carry == 0
    elif compare(xs, ys) <= 0:
        action = "saturate"
        result = [(xs[0]-ys[0]) % B if plant == "A3" else 0]
        return pvalue(result), result, stages, count, action
    else:
        borrow = 0
        for i, l in enumerate(xs):
            r, enter = limb(ys, i), borrow
            adjusted = r+enter
            if plant == "A2" and i and l == 0 and r == 0 and enter:
                adjusted = 0
            word = (l-adjusted) % B
            stored = i < count
            if stored:
                result[i] = word
            elif word:
                stages.append([i, l, r, enter, adjusted, word, None, 0])
                return None, [], stages, count, "sub_capacity"
            # a1_nat.c:111 uses the original r, NOT the altered adjusted word.
            borrow = int(l < r+enter)
            stages.append([i, l, r, enter, adjusted, word, borrow, int(stored)])
        ok = borrow == 0
    while len(result) > 1 and result[-1] == 0:
        result.pop()
    return pvalue(result) if ok else None, result, stages, count, action


def modeled(x, y, op, plant=None):
    xs, ys, add = limbs(x), limbs(y), op == "Add"
    width, observed = bit_scan(xs, ys, add, plant)
    v = validate(xs, ys, observed)
    # Compute the limb path even on trace rejection only as a separate
    # counterfactual. Source calculate returns before reserve/arithmetic then.
    value, words, steps, count, action = calculate_limbs(xs, ys, width, add, plant)
    return {"scan_width": width, "reads": observed, "validator": v,
            "limb_value": None if value is None else str(value),
            "limb_width": None if value is None else limb_width(words),
            "limb_words": words, "limb_steps": steps, "reserve_word_count": count,
            "arithmetic_path": action, "adapter_reaches_arithmetic": v["accepted"],
            "adapter_result_fields": [width, str(value)] if v["accepted"] and value is not None else None}


def classify(want, got):
    width, value, trace = want
    trace_ok = got["reads"] == trace
    valid = got["validator"]["accepted"]
    model_width = got["scan_width"]
    out = got["limb_value"]
    if not valid:
        if not trace_ok and out == str(value) and width == model_width:
            return "trace_only_refusal"
        return "other"
    if not trace_ok:
        return "other"
    if out is None:
        return "calculation_failure"
    if out != str(value):
        return "changed_value"
    if model_width != width or got["limb_width"] != width:
        return "changed_width"
    return "unchanged"


def population():
    values = sorted({0, 1, 2} | {2**k+d for k in CUTS for d in (-1, 0, 1)})
    need(len(values) == 27 and len(OPS)*len(values)**2 == N, "bad population")
    rows = sorted(itertools.product(values, values, OPS),
                  key=lambda r: (max(len(bits(r[0])), len(bits(r[1]))), *r))
    return values, rows


def label(x, y, op):
    return [max(len(bits(x)), len(bits(y))), str(x), str(y), op]


def witness(index, x, y, op, want, got, plant=None):
    w, val, tr = want
    return {"index": index, "key": label(x, y, op), "plant": plant,
            "operand_widths": [len(bits(x)), len(bits(y))],
            "expected_scan_width": w, "expected_value": str(val),
            "expected_reads": tr, "modeled": got,
            "outcome": classify(want, got)}


def controls(fixtures):
    output = []
    for f in fixtures["same_count_changes"]:
        x, y = map(int, f["operands"])
        op = f["op"]
        w, value, tr = integer_oracle(x, y, op)
        candidate = [row[:] for row in tr]
        if f["edit"] == "swap_first_two":
            need(candidate[0][2] == candidate[1][2], "not equal bits")
            candidate[0], candidate[1] = candidate[1], candidate[0]
        elif f["edit"] == "move_left_zero_to_index_one":
            need(candidate[0] == [1, 0, 1] and [1, 1, 1] in tr, "index fixture not isolating tag")
            candidate[0][1] = 1
        elif f["edit"] == "flip_first_bit":
            candidate[0][2] ^= 1
        else:
            raise ValueError(f["edit"])
        val = validate(limbs(x), limbs(y), candidate)
        need(not val["accepted"] and val["count_matches"] and val["first_bad"]["checks"] == f["first_checks"],
             "wrong same-count refusal " + f["name"])
        output.append({"name": f["name"], "key": label(x, y, op),
                       "value_held_fixed": str(value), "width_held_fixed": w,
                       "expected_reads": tr, "changed_reads": candidate, "validator": val})
    return output


def suite(fixtures):
    values, rows = population()
    counts = {p: Counter({o: 0 for o in OUTCOMES}) for p in ("healthy", *PLANTS)}
    peeks, firsts = {}, {}
    picks = {(int(f["operands"][0]), int(f["operands"][1]), f["op"]): f["name"]
             for f in fixtures["baseline_witnesses"]}
    finite = Counter()
    ext = Counter()
    highest = 0
    digest = hashlib.sha256()
    for i, (x, y, op) in enumerate(rows):
        need(i < N, "CAPPED labeled cases")
        want = integer_oracle(x, y, op)
        w, value, reads = want
        base = modeled(x, y, op)
        need(classify(want, base) == "unchanged", "healthy mismatch " + str(label(x,y,op)))
        need(base["validator"]["count_matches"], "healthy count")
        counts["healthy"]["unchanged"] += 1
        finite["labeled_cases"] += 1
        finite["healthy_callbacks"] += len(reads)
        ext["healthy"] = max(ext["healthy"], len(reads))
        a, b = len(bits(x)), len(bits(y))
        finite["left_wider" if a>b else "right_wider" if a<b else "equal_width"] += 1
        if value == 0:
            finite["zero_add" if op=="Add" else "zero_sub"] += 1
        if op == "Sub" and x < y:
            finite["strictly_negative_sub"] += 1
        if (x,y,op) in picks:
            peeks[picks[(x,y,op)]] = witness(i,x,y,op,want,base)
        row_summary = [label(x,y,op),w,str(value),reads]
        for p in PLANTS:
            got = modeled(x, y, op, p)
            ext[p] = max(ext[p], len(got["reads"]))
            verdict = classify(want, got)
            counts[p][verdict] += 1
            row_summary.append(verdict)
            need(verdict not in ("other", "changed_width", "calculation_failure"),
                 f"unexpected {p} {verdict} at {x}, {y}, {op}")
            if verdict != "unchanged" and p not in firsts:
                firsts[p] = witness(i,x,y,op,want,got,p)
        # Deterministic fingerprint of complete ordered finite result records.
        digest.update(json.dumps(row_summary, separators=(",",":")).encode("ascii")+b"\n")
    need(finite["labeled_cases"] == N and ext["healthy"] == 194 and len(peeks) == len(picks),
         "population/bound/witness coverage")
    need(set(firsts) == set(PLANTS), "a plant lacks a witness")
    for p, f in fixtures["predicted_first"].items():
        res = firsts[p]
        need(res["key"] == f["key"] and res["outcome"] == f["outcome"] and
             res["modeled"]["adapter_result_fields"] == f["mapped_fields"],
             "first witness differs from prediction " + p)
    same = controls(fixtures)
    return {
        "scope": "INFERENCE from finite source-shaped models; no C or compiled run",
        "commit": PIN,
        "recipe": {"k": list(CUTS), "operand_rule": "{0,1,2} union {2^k+d : d=-1,0,1}",
                   "operands": [str(n) for n in values], "op": list(OPS),
                   "order": ["max operand width", "numeric left", "numeric right", "operation"],
                   "index_base": 0, "zero_width": 1, "limb_bits": 32, "labels": N,
                   "callback_cap": CAP, "generator": "check_digits.py:population,suite",
                   "ordered_result_sha256": digest.hexdigest(),
                   "result_digest_format":
                       "ASCII JSON compact separators plus LF each; each row [key,width,decimal_value,expected_reads,A1_outcome,A2_outcome,A3_outcome,A17_PAD_outcome]"},
        "read_fields": ["operand", "zero_based_bit_index", "bit_value"],
        "limb_step_fields": ["zero_based_limb", "left_word", "right_word",
                             "carry_or_borrow_in", "right_word_used",
                             "output_word", "carry_or_borrow_out", "stored_0_or_1"],
        "population_counts": dict(finite),
        "max_callbacks": dict(ext),
        "outcomes": {p: dict(n) for p, n in counts.items()},
        "first_witnesses": firsts, "selected_healthy": peeks,
        "synthetic_same_count": same,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", type=Path, default=Path("inputs"))
    ap.add_argument("--fixtures", type=Path, default=Path("delivery/FIXTURES.json"))
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", type=Path)
    mode.add_argument("--verify", type=Path)
    arg = ap.parse_args()
    observed = bind(arg.inputs)
    fixtures = json.loads(bounded_read(arg.fixtures, 8192))
    out = suite(fixtures)
    raw = (json.dumps(out, indent=None, separators=(",",":"), ensure_ascii=True)+"\n").encode("utf-8")
    need(len(raw) < 100000, "CAPPED output")
    if arg.write:
        with arg.write.open("xb") as fp:
            fp.write(raw)
    else:
        need(raw == bounded_read(arg.verify, 100000), "delivery bytes differ")
    print(f"PASS {len(observed)} public input digests; {N} labels, four overlays on same labels, "
          f"{len(out['synthetic_same_count'])} same-count negative controls")
    print("population_counts", json.dumps(out["population_counts"], sort_keys=True))
    print("max_callbacks", json.dumps(out["max_callbacks"], sort_keys=True))
    for p, c in out["outcomes"].items():
        f = out["first_witnesses"].get(p)
        print(p, json.dumps(c), "first", None if f is None else
              [f["index"], f["key"], f["modeled"]["adapter_result_fields"]])
    print("ordered_result_sha256", out["recipe"]["ordered_result_sha256"])
    print("NOT RUN source code, builds, generated images, randomized differential, historical captures")


if __name__ == "__main__":
    main()
