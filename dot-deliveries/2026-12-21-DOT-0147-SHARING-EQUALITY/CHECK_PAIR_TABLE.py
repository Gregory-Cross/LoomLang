#!/usr/bin/env python3
"""Read the serialized ledger without loading the shadow model or any Loom source."""
import functools
import gzip
import resource
from collections import Counter
from pathlib import Path

BOUND = 1 << 30
ROOTS = 256
TOTAL = 2 * ROOTS * ROOTS
MAX_ROW = 64
MAX_VISITS = 32
PATH = Path(__file__).resolve().parent / "PAIRS.tsv.gz"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def main():
    require(all(0 < limit <= BOUND for limit in resource.getrlimit(resource.RLIMIT_AS)),
            "run with a virtual-memory ceiling of at most 1 GiB")
    expected_header = "store\tleft_id\tright_id\tequal\tfirst_mismatch_path\tvisits\n"
    tallies = {s: Counter() for s in "FR"}
    total_visits = Counter()
    with gzip.open(PATH, "rt", encoding="utf-8", newline="") as ledger:
        read = functools.partial(ledger.readline, MAX_ROW)
        require(read() == expected_header, "unexpected table schema")
        for ordinal in range(TOTAL):
            store = "FR"[ordinal // (ROOTS * ROOTS)]
            left, right = divmod(ordinal % (ROOTS * ROOTS), ROOTS)
            difference = left ^ right
            if difference == 0:
                target = ["1", "-", "1"]
                prefix = 8
            else:
                prefix = 8 - difference.bit_length()
                target = ["0", format(prefix, "03b"), str(4 + prefix.bit_count())]
            row = read()
            require(len(row) < MAX_ROW and row.endswith("\n"), f"missing or oversize row at ordinal {ordinal}")
            cols = row[:-1].split("\t")
            require(cols == [store, str(left), str(right)] + target, f"bad serialized row at ordinal {ordinal}")
            visits = int(cols[5])
            require(visits < MAX_VISITS, "CAPPED serialized comparison")
            tallies[store][prefix] += 1
            total_visits[store] += visits
        require(read() == "", "ledger has unexpected additional rows")
    require(tallies["F"] == tallies["R"], "insertion-order distributions differ")
    require(dict(tallies["F"]) == {0:32768, 1:16384, 2:8192, 3:4096, 4:2048,
                                     5:1024, 6:512, 7:256, 8:256}, "bad prefix distribution")
    require(dict(total_visits) == {"F": 300032, "R": 300032}, "bad visit totals")
    print(f"PASS independently derived serialized rows={TOTAL} F_visits={total_visits['F']} "
          f"R_visits={total_visits['R']} exact ID/path/order/visit agreement")


if __name__ == "__main__":
    main()
