"""Formulation 1: clip manually supplied linear event lists at selected balances.

No checked fixture tree, evaluator, width calculation, or arithmetic result
calculation is used here. The TSV contains the hand predictions.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVENT_LIMIT, BALANCE_LIMIT = 32, 68


def read_paper():
    traces = defaultdict(list)
    with (HERE / "PAPER-TRACES.tsv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source, delimiter="\t"):
            found = traces[row["fixture"]]
            if len(found) == EVENT_LIMIT:
                raise SystemExit("CAPPED: paper event limit")
            if int(row["ordinal"]) != len(found) + 1:
                raise ValueError("bad handwritten event numbering")
            invoice = {key: int(row[key]) for key in ("A", "R", "T", "W", "total")}
            if invoice["total"] != sum(invoice[key] for key in ("A", "R", "T", "W")):
                raise ValueError("bad handwritten invoice sum")
            previous = found[-1][0] if found else 0
            new = int(row["cumulative"])
            if invoice["total"] < 1 or new - previous != invoice["total"]:
                raise ValueError("bad handwritten cumulative charge")
            found.append((new, {
                "site": {
                    "definition_index": int(row["definition_index"]),
                    "path": json.loads(row["path"]),
                    "offset": int(row["offset"]),
                },
                "event": row["event"],
                "operands": [] if row["operands"] == "-" else row["operands"].split(";"),
                "invoice": invoice,
                "paid_value": row["paid_value"],
                "effect": row["paid_action"],
            }))
    if len(traces) != 12:
        raise ValueError("NOT RUN: expected exactly twelve paper fixture selections")
    return traces


def select_rows(traces):
    for name, events in traces.items():
        balances = {0, 1 + events[-1][0]}
        for cumulative, _ in events:
            balances.update((cumulative - 1, cumulative))
        if len(balances) > BALANCE_LIMIT:
            raise SystemExit("CAPPED: paper balance limit")
        for budget in sorted(balances):
            reached, used, first_unpaid = [], 0, None
            for updated, quote in events:
                paid = updated <= budget
                debit = updated - used if paid else 0
                reached.append({
                    **quote,
                    "paid_value": quote["paid_value"] if paid else None,
                    "effect": quote["effect"] if paid else None,
                    "paid": paid,
                    "debit": debit,
                    "used_before": used,
                    "remaining_before": budget - used,
                    "used_after": used + debit,
                    "remaining_after": budget - used - debit,
                })
                if not paid:
                    first_unpaid = {
                        "cause": "fuel.insufficient",
                        "site": quote["site"],
                        "event": quote["event"],
                        "invoice": quote["invoice"],
                        "debit": 0,
                    }
                    break
                used = updated
            yield {
                "fixture": name, "budget": budget, "used": used, "remaining": budget - used,
                "terminal": "insufficient" if first_unpaid else "returned",
                "first_unpaid": first_unpaid, "returned": None if first_unpaid else reached[-1]["paid_value"],
                "events": reached,
            }


def main():
    traces = read_paper()
    rows = list(select_rows(traces))
    with (HERE / "PREDICTIONS.jsonl").open("x", encoding="utf-8", newline="\n") as out:
        for row in rows:
            out.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
    completions = sum(row["terminal"] == "returned" for row in rows)
    print(f"fixtures={len(traces)} handwritten_events={sum(map(len, traces.values()))}")
    print(f"selected={len(rows)} returned={completions} insufficient={len(rows) - completions}")
    print(f"attempts={sum(len(r['events']) for r in rows)} paid={sum(e['paid'] for r in rows for e in r['events'])}")


if __name__ == "__main__":
    main()
