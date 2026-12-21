"""Format the hand-computed traces and the verified rows for the report appendix."""
import csv
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def md(columns, rows):
    print("| " + " | ".join(columns) + " |")
    print("| " + " | ".join("---" for _ in columns) + " |")
    for row in rows:
        print("| " + " | ".join(map(str, row)) + " |")
    print()


def appendices():
    trace = defaultdict(list)
    results = defaultdict(list)
    score = lambda q: "(" + ",".join(str(q[k]) for k in ("A", "R", "T", "W")) + ")"
    with (HERE / "PAPER-TRACES.tsv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source, delimiter="\t"):
            site = f"`{row['path']}@{row['offset']}`"
            values = row["operands"].replace(";", ", ")
            trace[row["fixture"]].append([
                row["ordinal"], site, row["event"], values, score(row),
                row["total"], row["cumulative"], row["paid_value"],
            ])
    with (HERE / "ACTUAL.jsonl").open(encoding="utf-8") as source:
        for row in map(json.loads, source):
            stop = row["first_unpaid"]
            if stop:
                at, q = stop["site"], stop["invoice"]
                path = json.dumps(at["path"], separators=(",", ":"))
                where = f"`{path}@{at['offset']}` {stop['event']}"
                unpaid = f"{score(q)} = {q['total']}"
            else:
                where, unpaid = "-", "-"
            paid = ",".join(str(e["debit"]) for e in row["events"] if e["paid"]) or "-"
            results[row["fixture"]].append([
                row["budget"], paid, row["used"], row["remaining"],
                where, unpaid, row["returned"] if row["returned"] is not None else "-",
            ])
    for name, events in trace.items():
        print(f"### {name}\n")
        md(("Step", "Site", "Event", "Operands", "(A,R,T,W)", "Debit", "Cum.", "Paid value"), events)
        md(("B", "Paid debits", "Used", "Remaining", "First unpaid site and event",
            "Unpaid (A,R,T,W) = total", "Return"), results[name])


if __name__ == "__main__":
    appendices()
