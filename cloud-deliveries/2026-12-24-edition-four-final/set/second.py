"""A second and a third source for each record.   python3 second.py STARTS.jsonl RECORDS.jsonl [--quiet]
Two programs that were written from the page alone, in the folder `second` beside this file: ev4, which also checks documents, and writer, which checks only some rules. They judge every document
and are held byte for byte against the record of the reference evaluator. Three outcomes for each of the two: same, silent (it has no rule for this document), OTHER. Exit 1 at any OTHER, or if both are silent."""
import collections, json, os, sys
sys.dont_write_bytecode = True; sys.set_int_max_str_digits(0)
AT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "second"); sys.path[:0] = [AT, os.path.join(AT, "writer")]
import ev4, writer
ev4.use("c12"); CHOICES = dict(writer.CHOICES, variant="c12")      # c12 is their name for the form of the page with both new prices, which is the final one


def by_writer(line, o):
    try: return tuple(writer.write(line, o, CHOICES)[:2])
    except writer.Silent as e: return None, str(e)


SOURCES = {"writer": by_writer, "ev4": lambda line, o: tuple(ev4.judge(line, o))}


def compare(rows):
    """rows = [(name, line, observer, exit, record)]; {name: {source: word}}"""
    out = collections.defaultdict(dict)
    for who, f in SOURCES.items():
        for name, line, o, code, text in rows:
            try: c, t = f(line, o)
            except RecursionError: c, t = None, "too deep for it"
            except Exception as e: c, t = "error", repr(e)
            if code == 2 and who == "writer" and c != 2: c, t = None, "it doesn't check this rule of the reader"      # it was written for documents that are right
            word = "silent" if c is None else "same" if (c, (t or "") if c == 0 else "") == (code, text if code == 0 else "") else "OTHER"
            if out[name].get(who) in (None, "same"): out[name][who] = word if word == "same" else f"{word}: {str(t)[:120]}" if c in (None, "error") else f"{word}: exit {c}"
    return out


def bad(got): return [n for n, g in got.items() if any(v.startswith("OTHER") for v in g.values()) or "same" not in g.values()]


if __name__ == "__main__":
    lines = {json.loads(l)["start"]: l.decode() for l in open(sys.argv[1], "rb").read().split(b"\n")[:-1]}
    rows = [(n, lines[n], o, code, text) for n, o, code, text in map(json.loads, open(sys.argv[2], encoding="utf-8"))]
    got = compare(rows); count = collections.Counter(tuple(sorted((k, v.split(":")[0]) for k, v in g.items())) for g in got.values())
    for n, g in got.items():
        if any(v != "same" for v in g.values()) and "--quiet" not in sys.argv: print(n, g)
    print(len(got), "documents;", {" ".join(f"{a} {b}" for a, b in k): v for k, v in count.items()}, "BAD:" if bad(got) else "", *bad(got))
    sys.exit(bool(bad(got)) or not got)
