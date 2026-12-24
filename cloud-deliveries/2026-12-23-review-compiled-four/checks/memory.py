"""Which storage does each of the seven ask for? The log of a run against a table made from the page and the source, and the machine's own count (the live record) against the log."""
import collections, json, rc, grid
from price import bits, price
words = lambda v: 4 * ((bits(v) - 1) // 32 + 1)
def spans(log):
    """Each request with its size, and whether it was given back before the run's last line of an event."""
    live, rows = {}, []
    for l in log[:-1]:
        k, n, was, p = l.split(); n = int(n)
        if k == "f": rows[live.pop(was)][2] = len(rows); continue
        if k == "r" and was in live: i = live.pop(was); live[p] = i; rows[i][1] = max(rows[i][1], n); continue
        live[p] = len(rows); rows.append([k, n, None])
    return rows, live
X = [0, 1, 7, 2**32 - 1, 2**32, 2**64 + 5, 2**200 + 9]; ok = bad = 0; block = None; shown = {}
for op in ("mul", "divmod", "shl", "shr", "and", "or", "xor"):
    image, _ = rc.build(grid.start(op, 1, 1, 1, 1), "production")
    for x in X:
        for y in X:
            if op == "shl" and y > 10**5: y = 77
            row, w, c = price(op, x, y); logs = []
            for stop in ("before-quote", None):
                raw = grid.start(op, x, y, 10**7, 10**7, dict(selection=["d", "n", 1], after="before-quote", cause="t") if stop else "no-external-interruption")
                code, out, err, live, log = rc.run(image, rc.offer(raw, "ordinary"), log=True); rows, left = spans(log); assert not code and not left
                logs.append((collections.Counter((k, n) for k, n, _ in rows if k == "c"), live))
            more = logs[1][0] - logs[0][0]; made = logs[1][1]["blocks_allocated"] - logs[0][1]["blocks_allocated"]; owners = logs[1][1]["owners_acquired"] - logs[0][1]["owners_acquired"]
            if block is None: block = min(n for (k, n) in more if n > 60)        # the first case is 0*0: one block and one word
            due = collections.Counter()
            # A number that a line shows in decimal is copied for the time of the spelling: twice in the event's line (Stage, publication), once in the projection.
            def number(v): due["c", block] += 1; due["c", words(v)] += 1; due["c", words(v)] += 1 if row == "shl.zero" else 3   # the lines of shl.zero spell their 0 without a copy
            if row == "mul.natural": due["c", words(x) + words(y)] += 1; number(x * y); hold = 1
            elif row == "divmod.zero": due["c", block + 16] += 1; due["c", 4] += 1; due["c", words(x)] += 1; hold = 3
            elif row == "divmod.short": number(0); number(x); due["c", block + 16] += 1; hold = 3
            elif row == "divmod.funded": due["c", words(x) + 4] += 1; number(x // y); number(x % y); due["c", block + 16] += 1; hold = 3
            else: number({"shl": lambda: x << y, "shr": lambda: x >> y, "and": lambda: x & y, "or": lambda: x | y, "xor": lambda: x ^ y}[op]()); hold = 1
            blocks = sum(v for (k, n), v in due.items() if n in (block, block + 16))
            good = more == due and made == blocks and owners == hold; ok += good; bad += not good
            if not good and bad < 6: print("DIFFERS", op, x, y, row, dict(more), dict(due), made, blocks, owners, hold)
            if x == 2**200 + 9 and y in (0, 2**64 + 5, 77, 7) or row == "divmod.short": shown.setdefault(row, (hex(x), hex(y), dict(due), blocks, owners))
print("block", block, "bytes; pairs that agree", ok, "that differ", bad)
for k, v in shown.items(): print(k, *v)
