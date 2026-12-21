"""Cross-check the serialized census without importing or running either model."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import resource


def no_dups(items):
    out = {}
    for key, val in items:
        assert key not in out, key
        out[key] = val
    return out


def main():
    assert __debug__
    assert resource.getrlimit(resource.RLIMIT_AS) == (1 << 30, 1 << 30)
    with Path("TUPLES.json").open("rb") as stream:
        raw = stream.read(262145)
    if len(raw) > 262144:
        print("CAPPED: census exceeds 262144 bytes")
        raise SystemExit(2)
    assert raw.endswith(b"\n") and b"\r" not in raw and not raw.startswith(b"\xef\xbb\xbf")
    data = json.loads(raw, object_pairs_hook=no_dups)
    quotes = data["quotes"]
    rows = data["comparisons"]
    assert len(quotes) == 156 and len(rows) == 468
    domain = {x for k in (0, 1, 2, 3) for x in product(("0", "H", "none", "E", "D"), repeat=k)}
    by_fields = {tuple(q["fields"]): q for q in quotes}
    assert set(by_fields) == domain
    by_site = {q["site"]: q for q in quotes}
    assert len(by_site) == len(domain)
    buckets = Counter()
    for fields, q in by_fields.items():
        n, h = len(fields), fields.count("H")
        a, r = 61*h+(n-h), n+1
        assert q["event"] == "Tuple" and q["estimate"] == "Known"
        assert q["observed"] == q["predicted"] == dict(A=a, R=r, T=0, W=0, total=a+r)
        assert q["field_parts"] == [61 if f == "H" else 1 for f in fields]
        assert by_fields[fields[::-1]]["site"] == q["reverse_site"]
        buckets[n,h] += 1
    assert buckets == {(0,0):1, (1,0):4, (1,1):1, (2,0):16, (2,1):8, (2,2):1,
                       (3,0):64, (3,1):48, (3,2):12, (3,3):1}
    assert { (x["field_count"],x["H_count"]):x["lists"] for x in data["histogram"] } == buckets

    visited = set()
    for row in rows:
        site, offset, got = row["site"], row["offset"], row["observed"]
        assert (site,offset) not in visited
        visited.add((site,offset))
        invoice = by_site[site]["observed"]
        cost = invoice["total"]
        budget = cost+offset
        counter = 0 if offset == -1 else 1
        account = dict(budget=budget, used=counter*cost, remaining=budget-counter*cost)
        assert (got["initial_budget"], got["offset"], got["accounting"]) == (budget, offset, account)
        assert (got["request_count"], got["callback_count"]) == (1, counter)
        if counter:
            assert got["result"] == "Ok" and got["stop"] is None
            assert got["callback_accounting"] == account
            assert got["callback_bill"] == dict(event="Tuple", invoice=invoice)
            assert got["returned"] == "counted"
        else:
            assert got["result"] == "Error"
            assert got["returned"] is got["callback_accounting"] is got["callback_bill"] is None
            assert got["stop"] == dict(cause="fuel.insufficient", invoice=invoice,
                                       failed_event="Tuple", at=site, failed_operation_debit=0,
                                       accounting=account)
    assert visited == {(site,offset) for site in by_site for offset in (-1,0,1)}
    print(f"Author readback PASS: {len(quotes)} unique quote sites, {len(visited)} unique site/budget rows, "
          f"{len(buckets)} histogram buckets; TUPLES.json SHA-256 {sha256(raw).hexdigest()}")


if __name__ == "__main__":
    main()
