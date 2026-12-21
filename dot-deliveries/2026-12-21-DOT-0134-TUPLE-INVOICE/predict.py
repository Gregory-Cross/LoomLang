"""Generate the closed-form prediction ledger, without running the list-fold model."""
import json
import resource
from pathlib import Path


def json_rows(path, header, rows):
    # One UTF-8 JSON record per line. The object is ordinary JSON, not JSONL.
    head = json.dumps(header, separators=(",", ":"), ensure_ascii=False)[:-1]
    lines = [json.dumps(row, separators=(",", ":"), ensure_ascii=False) for row in rows]
    path.write_text(head + ',\n"rows":[\n' + ",\n".join(lines) + "\n]}\n",
                    encoding="utf-8", newline="\n")


def main():
    cap = (1 << 30, 1 << 30)
    assert resource.getrlimit(resource.RLIMIT_AS) == cap
    fixture = Path("FIXTURES.json")
    assert fixture.stat().st_size <= 4096
    f = json.loads(fixture.read_text(encoding="utf-8"))
    alphabet = f["ordered_alphabet"]
    assert alphabet == ["0", "H", "none", "E", "D"]
    assert f["arities"] == [0, 1, 2, 3] and f["budget_offsets"] == [-1, 0, 1]
    assert int(f["nodes"]["H"]["decimal"]) == 2**60

    rows = []
    for n in f["arities"]:
        # Invert the base-five index to specify the predicted orders.
        for number in range(5**n):
            digits = [(number // (5**i)) % 5 for i in reversed(range(n))]
            fields = [alphabet[i] for i in digits]
            h = digits.count(1)
            c = 1 + 2*n + 60*h
            invoice = dict(A=n+60*h, R=n+1, T=0, W=0, total=c)
            site = f"s{len(rows)+1:03}"
            short = dict(budget=c-1, used=0, remaining=c-1)
            exact = dict(budget=c, used=c, remaining=0)
            surplus = dict(budget=c+1, used=c, remaining=1)
            stop = dict(cause="fuel.insufficient", invoice=invoice, failed_event="Tuple",
                        at=site, failed_operation_debit=0, accounting=short)
            rows.append(dict(site=site, fields=fields, invoice=invoice, thresholds=[
                dict(offset=-1, initial_budget=c-1, result="Error", accounting=short,
                     request_count=1, callback_count=0, callback_accounting=None,
                     callback_bill=None, returned=None, stop=stop),
                dict(offset=0, initial_budget=c, result="Ok", accounting=exact,
                     request_count=1, callback_count=1, callback_accounting=exact,
                     callback_bill={"event":"Tuple","invoice":invoice},
                     returned="counted", stop=None),
                dict(offset=1, initial_budget=c+1, result="Ok", accounting=surplus,
                     request_count=1, callback_count=1, callback_accounting=surplus,
                     callback_bill={"event":"Tuple","invoice":invoice},
                     returned="counted", stop=None),
            ]))
    assert len(rows) == 156 and sum(len(row["thresholds"]) for row in rows) == 468
    json_rows(Path("PREDICTIONS.json"), {
        "kind": "predicted_only_not_run", "memory_limit_bytes": cap[0],
        "formula": "n=field count; h=H count; ell(0)=1; ell(H)=61; A=n+60h; R=n+1; T=W=0; total=1+2n+60h",
        "quote_count": 156, "payment_expectation_count": 468,
    }, rows)
    print(f"RLIMIT_AS soft/hard={cap[0]}/{cap[1]}; predictions written: "
          f"{len(rows)} invoices and {3*len(rows)} threshold expectations")


if __name__ == "__main__":
    main()
