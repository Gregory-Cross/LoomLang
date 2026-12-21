"""Source-shaped radix ledger versus exact integer/price equations; no compiler imports."""
import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path

PIN = "554bea9417426cbcedfb2d0117e2b274058d5a66"
B, MASK = 1 << 30, (1 << 30) - 1
HOST_MAX = (1 << 62) - 1
OPS = ("add", "sub", "mul")
MODES = ("zero", "max", "alt0")
TOPS = ("min", "max")
LABEL_LIMIT = 500
QUOTE_LIMIT = 9000
ARRAY_LIMIT = 12
WIDTH_ERROR = "Meter.natural_bits requires positive measured widths"
PRICE = {"add": ("sum", "max+1", "0", "max"),
         "sub": ("sum", "left", "0", "max"),
         "mul": ("sum", "sum", "0", "product")}


def reverse_pack(ds):
    acc = 0
    for digit in reversed(ds):
        acc = acc * B + digit
    return acc


def as_native_nat(n):
    assert 0 <= n <= HOST_MAX
    digits, steps = [], []
    while n:
        steps.append([n, n & MASK, n >> 30])
        digits.append(n & MASK)
        n >>= 30
        assert len(digits) <= ARRAY_LIMIT
    return digits, steps


def normalize(ds):
    while ds and ds[-1] == 0:
        ds.pop()
    assert len(ds) <= ARRAY_LIMIT
    return ds


def small(ds, factor, initial, mutation=None):
    assert 1 <= factor <= 30 and 0 <= initial < factor
    assert len(ds) + 1 <= ARRAY_LIMIT
    carry, steps, result = initial, [], []
    for i, digit in enumerate(ds):
        part = digit * factor + carry
        assert 0 <= part <= factor * B - 1 <= HOST_MAX
        limb, new_carry = part & MASK, part >> 30
        assert 0 <= new_carry < factor
        steps.append([i, digit, carry, part, limb, new_carry])
        result.append(limb)
        carry = new_carry
    result.append(carry if mutation != "drop_multiply_carry" else 0)
    return normalize(result), steps, carry


def plus(a, b, mutation=None):
    length = max(len(a), len(b))
    if length == 0:
        return [], [], 0
    assert length+1 <= ARRAY_LIMIT
    carry, steps, result = 0, [], []
    for i in range(length):
        left = a[i] if i < len(a) else 0
        right = b[i] if i < len(b) else 0
        part = left + right + carry
        assert 0 <= part <= 2 * B - 1 <= HOST_MAX
        limb, new_carry = part & MASK, part >> 30
        assert 0 <= new_carry <= 1
        steps.append([i, left, right, carry, part, limb, new_carry])
        result.append(limb)
        carry = new_carry
    result.append(carry if mutation != "drop_add_carry" else 0)
    return normalize(result), steps, carry


def width_from_lower(m, count, mutation=None):
    local_m = 0 if mutation == "top_only" else m + (mutation == "use_length")
    m_nat, conv_m = as_native_nat(local_m)
    k_nat, conv_k = as_native_nat(count)
    prod, mult_steps, mult_carry = small(m_nat, 30, 0, mutation)
    width, add_steps, add_carry = plus(prod, k_nat, mutation)
    return {"m": m, "k": count,
            "of_nonnegative_int_m": [m_nat, conv_m], "of_nonnegative_int_k": [k_nat, conv_k],
            "product": prod, "multiply_steps": mult_steps, "multiply_terminal_carry": mult_carry,
            "width": width, "add_steps": add_steps, "add_terminal_carry": add_carry}


def fn_width(ds, mutation=None):
    assert len(ds) <= ARRAY_LIMIT and all(0 <= d < B for d in ds) and (not ds or ds[-1] > 0)
    if not ds:
        return (1 if mutation == "promote_zero_early" else 0), 0, None
    top, count = ds[-1], 0
    while top > 0:
        count += 1
        top >>= 1
    rec = width_from_lower(len(ds) - 1, count, mutation)
    return reverse_pack(rec["width"]), count, rec


def part(b, mutation=None):
    return b if mutation == "missing_meter_minimum" else max(1, b)


def model_quote(op, a, b, mutation=None):
    if (a == 0 or b == 0) and mutation != "clamp_measured_zero":
        return {"invalid_argument": WIDTH_ERROR}
    if mutation == "clamp_measured_zero":
        a, b = max(a, 1), max(b, 1)
    if mutation == "swap_widths":
        a, b = b, a
    m = a if a >= b else b
    choices = {"left": a, "sum": a + b, "max": m, "max+1": m + 1, "product": a*b, "0": 0}
    fields = [choices[x] for x in PRICE[op]]
    if mutation == "compensate_invoice" and op == "add":
        fields[1] -= 1
        fields[3] += 1
    return ["Arithmetic." + op] + fields + [sum(fields)]


def oracle_quote(op, a, b):
    # Transcribed by result and positional parts from METER.md; no source selector lookup.
    if not a or not b:
        return {"invalid_argument": WIDTH_ERROR}
    if op == "add":
        w = sorted([a,b])[-1]
        return ["Arithmetic.add", a+b, w+1, 0, w, a+b+2*w+1]
    if op == "sub":
        w = sorted([a,b])[-1]
        return ["Arithmetic.sub", a+b, a, 0, w, 2*a+b+w]
    return ["Arithmetic.mul", a+b, a+b, 0, a*b, 2*(a+b)+a*b]


def digits_for(L, k, hi, lo):
    most = (1 << (k-1)) if hi == "min" else (1 << k)-1
    lower = ([0]*(L-1) if lo == "zero" else [MASK]*(L-1) if lo == "max"
             else [MASK*(i%2) for i in range(L-1)])
    return lower + [most]


def oracle_width(ds):
    value = sum(d * (B**i) for i,d in enumerate(ds))
    return value, int.bit_length(value)


def check_carries(rec):
    m, k = rec["m"], rec["k"]
    assert reverse_pack(rec["of_nonnegative_int_m"][0]) == m
    assert reverse_pack(rec["of_nonnegative_int_k"][0]) == k
    assert reverse_pack(rec["product"]) == 30*m
    assert reverse_pack(rec["width"]) == 30*m+k
    return rec


def build():
    concrete, tmap, syms, zero_guards, mutants = [], {}, [], [], []
    values = set()
    quote_order = [(orientation,op) for orientation,op in product(("x,0","0,x"),OPS)]
    for L,k,top,lowers in [*product(range(1,9),range(1,31),TOPS,MODES),(0,0,"zero","empty")]:
        key = f"L{L:02d}-k{k:02d}-{top}-{lowers}"
        ds = digits_for(L,k,top,lowers) if L else []
        source_width, shift_steps, arith = fn_width(ds)
        value, expected_width = oracle_width(ds)
        assert expected_width == source_width == (30*(L-1)+k if L else 0)
        assert shift_steps == k
        t = f"{L-1},{k}" if L else None
        if arith is not None:
            assert tmap.setdefault(t,check_carries(arith)) == arith
        p, q = part(source_width), part(0)
        quotes = []
        for orient,op in quote_order:
            measured = [p,q] if orient == "x,0" else [q,p]
            expected = [max(1,expected_width),1] if orient == "x,0" else [1,max(1,expected_width)]
            assert measured == expected
            invoice = model_quote(op,*measured)
            assert invoice == oracle_quote(op,*expected)
            quotes.append(invoice)
        concrete.append([key,ds,str(value),shift_steps,t,source_width,p,quotes])
        values.add(value)
    assert len(concrete)==1441 and len({row[0] for row in concrete})==1441
    assert len(tmap)==240 and len(values)==1240
    assert all(rec["multiply_terminal_carry"]==rec["add_terminal_carry"]==0 for rec in tmap.values())

    cases = [("threshold",j,k,offset,(B**j-k)//30+offset) for j,k,offset in
             product((1,2),range(1,31),range(-2,3))]
    cases += [("shared",None,k,None,m) for k,m in product(range(1,31),(0,1,B-1,B,B+1))]
    split = {f"j{j}":Counter() for j in (1,2)}
    shared_split = {f"j{j}":Counter() for j in (1,2)}
    carry_counts = {"threshold":Counter(), "shared":Counter()}
    def grade(x,k,t):
        return "product_cross" if x>=t else "addition_only" if x+k>=t else "below"
    for family,j,k,offset,m in cases:
        rec = check_carries(width_from_lower(m,k))
        if j is None:
            windows = {f"j{i}":grade(30*m,k,B**i) for i in (1,2)}
            for key,g in windows.items():
                shared_split[key][g]+=1
        else:
            key=f"j{j}"
            windows={key:grade(30*m,k,B**j)}
            split[key][windows[key]]+=1
            assert (rec["multiply_terminal_carry"] not in (0,)) == (windows[key]=="product_cross")
            assert (rec["add_terminal_carry"] not in (0,)) == (windows[key]=="addition_only")
        carry_counts[family]["no_terminal_carry"] += not (rec["multiply_terminal_carry"] or rec["add_terminal_carry"])
        carry_counts[family]["multiply_terminal_carry"] += rec["multiply_terminal_carry"] > 0
        carry_counts[family]["addition_terminal_carry"] += rec["add_terminal_carry"] > 0
        carry_counts[family]["multiply_any_digit_carry"] += any(s[-1] for s in rec["multiply_steps"])
        carry_counts[family]["addition_any_digit_carry"] += any(s[-1] for s in rec["add_steps"])
        syms.append({"family":family,"j":j,"offset":offset,"windows":windows,"trace":rec})
    assert len(syms)==450<=LABEL_LIMIT
    assert split=={"j1":{"below":89,"addition_only":27,"product_cross":34},
                   "j2":{"below":89,"addition_only":15,"product_cross":46}}
    for op,(a,b) in product(OPS,((0,1),(1,0),(0,0))):
        observed = model_quote(op,a,b)
        assert observed == oracle_quote(op,a,b) == {"invalid_argument":WIDTH_ERROR}
        zero_guards.append([op,a,b,observed])
    number_quotes = len(concrete)*len(quote_order)+len(zero_guards)
    assert number_quotes==8655<=QUOTE_LIMIT

    def sense(name, req, base, changed, detects="width"):
        assert base!=changed, (name, req)
        mutants.append({"mutation":name,"request":req,"against":detects,
                         "expected":base,"changed":changed})
    for variant, ds in [("top_only",[0,1]),("use_length",[1]),("promote_zero_early",[])]:
        base=oracle_width(ds)[1]
        observed=fn_width(ds,variant)[0]
        sense(variant, {"limbs":ds},base,observed)
    for variant,m,k in [("drop_multiply_carry",B//30+1,1),("drop_add_carry",B//30,4)]:
        sense(variant,{"m":m,"k":k},30*m+k,
              reverse_pack(width_from_lower(m,k,variant)["width"]))
    for variant,a,b in [("missing_meter_minimum",0,0),("clamp_measured_zero",0,1),
                         ("compensate_invoice",1,1)]:
        if variant=="missing_meter_minimum":
            baseline=model_quote("add",part(a),part(b))
            changed=model_quote("add",part(a,variant),part(b,variant))
        elif variant=="clamp_measured_zero":
            baseline=oracle_quote("add",a,b)
            changed=model_quote("add",a,b,variant)
        else:
            baseline=oracle_quote("add",a,b)
            changed=model_quote("add",a,b,variant)
            assert changed[-1]==baseline[-1]
        sense(variant,{"op":"add","width_inputs":[a,b]},baseline,changed,
              "invoice_fields" if variant=="compensate_invoice" else "API outcome")
    a,b=2,1
    assert all(model_quote(op,a,b,"swap_widths")==oracle_quote(op,a,b) for op in ("add","mul"))
    sense("swap_widths",{"op":"sub","width_inputs":[a,b]},oracle_quote("sub",a,b),
          model_quote("sub",a,b,"swap_widths"),"operand order in R and total")

    eq1=oracle_quote("sub",3,1);eq2=oracle_quote("sub",1,4)
    assert eq1!=eq2 and eq1[-1]==eq2[-1]
    assert number_quotes + 6 <= QUOTE_LIMIT
    maximum_array_observed = max(max(len(r["of_nonnegative_int_m"][0])+1,
                                     len(r["product"])+1,len(r["width"])) for r in
                                 [*tmap.values(),*(x["trace"] for x in syms)])
    maximum_array_observed = max(maximum_array_observed,max(len(c[1]) for c in concrete))
    assert maximum_array_observed<=ARRAY_LIMIT
    return {"format":"loom-0166-width-v1","public_pin":PIN,
            "limb_radix":B,"host_max":HOST_MAX,"limits":{"symbolic_labels":LABEL_LIMIT,
            "quotation_labels":QUOTE_LIMIT,"modeled_digit_array":ARRAY_LIMIT},
            "concrete_columns":["label","limbs_le","natural_decimal","top_shift_count",
                                "arithmetic_trace_key","bit_length","meter_part","invoices"],
            "invoice_columns":["event","A","R","T","W","total"],"quote_order":quote_order,
            "step_columns":{"of_nonnegative_int":["remaining","terminal_digit","remaining_shifted"],
                            "multiply":["index","digit","carry_in","part","output_digit","carry_out"],
                            "add":["index","left_digit","right_digit","carry_in","part","output_digit","carry_out"]},
            "concrete":concrete,"unique_concrete_values":len(values),"zero_width_branch":{
                "input_limbs":[],"width_limbs":[],"of_nonnegative_int_called":False,"multiply_called":False,"add_called":False,"meter_part":1},
            "concrete_width_paths":tmap,"symbolic":syms,"threshold_partitions":split,
            "shared_control_window_partitions":shared_split,"symbolic_carry_counts":carry_counts,
            "zero_width_guards":zero_guards, "quote_label_count":number_quotes,"max_modeled_digits":maximum_array_observed,
            "first_differences":{"baseline":[],"targeted_mutations":mutants,
                 "equal_total_different_invoice":{"sub_widths":[[3,1],[1,4]],"invoices":[eq1,eq2]},
                 "indistinguishable_on_invoice":{"swap_widths":["add","mul"],"promote_zero_early_then_meter_clamps":True}},
            "scope":"All bounded author's desk checks. Synthetic logical lengths are not array lengths deployed or allocated."}


def main():
    p=argparse.ArgumentParser()
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--write",type=Path);g.add_argument("--check",type=Path)
    arg=p.parse_args()
    result=build()
    payload=(json.dumps(result, separators=(",",":"),ensure_ascii=True)+"\n").encode("ascii")
    if arg.write:
        arg.write.write_bytes(payload)
    else:
        assert arg.check.read_bytes()==payload,"first byte or content divergence"
    print("PASS",len(result["concrete"]),"concrete labels,",result["unique_concrete_values"],"values,",
          len(result["symbolic"]),"symbolic labels,",result["quote_label_count"],"quote labels,",
          len(result["first_differences"]["targeted_mutations"]),"planted differences")
    print("partitions",json.dumps(result["threshold_partitions"],sort_keys=True))
    print("shared",json.dumps(result["shared_control_window_partitions"],sort_keys=True))
    print("digit carry counts",json.dumps(result["symbolic_carry_counts"],sort_keys=True))
    print("max modeled digits",result["max_modeled_digits"],"output bytes",len(payload))


if __name__ == "__main__":
    main()
