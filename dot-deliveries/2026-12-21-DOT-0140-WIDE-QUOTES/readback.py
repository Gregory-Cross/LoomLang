#!/usr/bin/env python3
"""Audit the serialized author ledger without importing the modeled checker."""
from collections import Counter
from itertools import product
import json
from pathlib import Path
import re
import resource


limit = 1024**3
soft, hard = resource.getrlimit(resource.RLIMIT_AS)
assert soft != resource.RLIM_INFINITY and soft <= limit
with Path("WIDTHS.json").open("rb") as f:
    raw = f.read(2**20 + 1)
assert len(raw) <= 2**20, "CAPPED: serialized ledger larger than 1 MiB"
assert not raw.startswith(b"\xef\xbb\xbf") and b"\r" not in raw and raw.endswith(b"\n")
data = json.loads(raw)
assert len(data["widths"]) == 7 and len(set(data["widths"])) == 7
domain = set(product(("Add", "Sub", "Mul"), data["widths"], data["widths"]))
status = Counter()
published_bits = 0
for trial in data["invoices"]:
    if not domain:
        raise AssertionError("CAPPED: extra invoice beyond the 147-case domain")
    op = trial["event"]["primitive"]
    domain.remove((op, trial["left"], trial["right"]))
    assert trial["document_invoice"] == trial["selector_invoice"]
    bill = trial["selector_invoice"]
    assert len(bill) == 5 and set(bill) == {"A", "R", "T", "W", "total"}
    assert all(re.fullmatch("0|[1-9][0-9]*", value) for value in bill.values())
    cost = int(bill["total"])
    assert cost == sum(map(int, (bill["A"], bill["R"], bill["T"], bill["W"])))
    assert [entry["balance"] for entry in trial["payments"]] == ["C-1", "C", "C+1"]
    for step, entry in enumerate(trial["payments"], -1):
        before, after = entry["initial"], entry["final"]
        budget, used, remaining = (int(after[k]) for k in ("budget", "used", "remaining"))
        published_bits = max(published_bits, budget.bit_length(), *(int(v).bit_length() for v in bill.values()))
        assert before == {"budget": str(cost + step), "used": "0", "remaining": str(cost + step)}
        assert budget == cost + step == used + remaining
        assert entry["request_count"] == 1 and entry["event"] == trial["event"]
        status[entry["outcome"]] += 1
        if step < 0:
            assert entry["outcome"] == "stop" and before == after
            assert entry["callback_count"] == 0 and entry["callback"] is None
            assert entry["failed_operation_debit"] == entry["debit"] == "0"
            assert entry["stop"] == {"cause": "Insufficient", "code": "fuel.insufficient",
                                     "failed_event": trial["event"], "at": entry["at"], "invoice": bill}
        else:
            assert entry["outcome"] == "callback-returned" and used == cost and remaining == step
            assert entry["callback_count"] == 1 and entry["failed_operation_debit"] is None
            assert entry["debit"] == str(cost) and entry["stop"] is None
            assert entry["callback"] == {"event": trial["event"], "invoice": bill, "accounting": after}
assert not domain and status == {"stop": 147, "callback-returned": 294} and published_bits == 201
zero_domain = set(product(("Add", "Sub", "Mul"), (("0", "1"), ("1", "0"), ("0", "0"))))
for entry in data["rejections"]:
    zero_domain.remove((entry["requested_event"]["primitive"], (entry["left"], entry["right"])))
    assert entry["payment_requests"] == entry["callback_count"] == 0
    assert all(entry[k] is None for k in ("quote", "event", "stop", "accounting", "failed_operation_debit"))
    assert entry["exception"] == "Invalid_argument"
assert not zero_domain and len(data["controls"]) == 7
print("Ledger readback: 147 unique invoices, 441 entries (147 stops, 294 callbacks), "
      "nine zero-width rejections, seven control records, 201 maximum published bits.")
