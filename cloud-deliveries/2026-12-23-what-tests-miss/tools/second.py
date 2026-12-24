"""A second source for each record.   python3 second.py DELIVERY-OF-DIVISION-PRICE VARIANT STARTS.jsonl RECORDS.jsonl [--quiet]
Two programs that were written from the page alone (ev4, which also checks documents, and writer, which checks only some rules; claude/cloud-2026-12-23-division-price, folder second) judge every document, and are compared byte for byte
with the record of the evaluator. Three outcomes for each of the two: same, silent (it has no rule for this document), OTHER."""
import collections, json, os, sys
sys.dont_write_bytecode = True; sys.set_int_max_str_digits(0)


def sources(at, variant):
    at = os.path.join(at, "second"); sys.path[:0] = [at, os.path.join(at, "writer")]
    import ev4, writer
    ev4.use(variant); choices = dict(writer.CHOICES, variant=variant)

    def a(line, o):
        try: return tuple(writer.write(line, o, choices)[:2])
        except writer.Silent as e: return None, str(e)

    def b(line, o):
        code, text = ev4.judge(line, o); return (code, text)
    return {"writer": a, "ev4": b}


def compare(at, variant, rows):
    """rows = [(name, line, observer, exit, record)]; {name: {source: word}}"""
    out = collections.defaultdict(dict)
    for who, f in sources(at, variant).items():
        for name, line, o, code, text in rows:
            try: c, t = f(line, o)
            except RecursionError: c, t = None, "too deep for it"
            except Exception as e: c, t = "error", repr(e)
            if code == 2 and who == "writer" and c != 2: c, t = None, "it doesn't check this rule of the reader"      # it was written for documents that are right
            word = "silent" if c is None else "same" if (c, (t or "") if c == 0 else "") == (code, text if code == 0 else "") else "OTHER"
            if out[name].get(who) in (None, "same"): out[name][who] = word if word == "same" else f"{word}: {str(t)[:120]}" if c in (None, "error") else f"{word}: exit {c}"
    return out


if __name__ == "__main__":
    lines = {json.loads(l)["start"]: l.decode() for l in open(sys.argv[3], "rb").read().split(b"\n")[:-1]}
    rows = []
    for n, o, code, text in map(json.loads, open(sys.argv[4], encoding="utf-8")): rows.append((n, lines[n], o, code, text))
    got = compare(sys.argv[1], sys.argv[2], rows); count = collections.Counter(tuple(sorted((k, v.split(":")[0]) for k, v in g.items())) for g in got.values())
    for n, g in got.items():
        if any(v != "same" for v in g.values()) and "--quiet" not in sys.argv: print(n, g)
    print(len(got), "documents;", {" ".join(f"{a} {b}" for a, b in k): v for k, v in count.items()})
