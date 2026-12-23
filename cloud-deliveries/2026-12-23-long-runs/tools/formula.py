"""The bytes of a record from the program and its input, without a run of either side.

`walk` is a small interpreter of the forms that long_programs.py writes. It gives for each line of the record what its length depends on. The
length is then
    K[kind] + C + a*A + o*O + ...   (the coefficients are fitted once, on SMALL, and kept in formula.json)
with C the length of start_context, A the finished arguments that wait in open calls (on every level), O the open argument lists, Q and P the
same for the operands of get, length, compare, add and sub, R the digits that the event reads one by one, and D's the digits of the counters.
Usage: formula.py fit | formula.py check KIND SIZE BYTES ..."""
import json, sys
from pathlib import Path
import long_programs as programs
HERE = Path(__file__).resolve().parent
KINDS = ("entry", "local", "literal", "call", "tuple", "get", "length", "add", "sub", "compare", "enter", "select")
NAMES = [*KINDS, "A", "O", "Q", "P", "own", "A*counters", "Q*counters", "read-add", "read-compare", "ordinal", "activation", "wide"]
SMALL = (("sum", 60), ("sum", 600), ("pairs", 13), ("pairs", 45), ("lookup", 45), ("lookup", 450), ("edges", 9), ("edges", 17), ("edges", 31))


def walk(d, line):
    """Calls line(kind, A, O, Q, P, own, read, ordinal, activation) for each line, in the order of the run."""
    pool = {}

    def value(k):
        if k not in pool:
            e = d["pool"][k]
            pool[k] = e if isinstance(e, int) else tuple(map(value, e[1])) if e[0] == "tuple" else ("case", e[1], e[3], value(e[4]))
        return pool[k]
    defs = d["program"]["definitions"]
    ordinal, activation = [0], [1]
    dig = lambda n: len(str(n))
    bits = lambda n: max(1, n.bit_length())

    def event(kind, at, own=0, read=0):
        ordinal[0] += kind not in ("enter", "select")
        line(kind, *at, own, read, dig(ordinal[0]), dig(activation[0]))

    def ev(f, s, env, at):
        """at = (A, O, Q, P). A call in last place of the body goes round the loop, so the depth here is that of the text."""
        while True:
            x = defs[f]["sites"][s]
            k = x[0]
            A, O, Q, P = at
            if k == "local":
                event("local", at); return env[x[1]]
            if k == "literal":
                event("literal", at); return value(x[1])
            if k == "let":
                raise NotImplementedError("let has a line of its own, which was not fitted")
            if k == "case_of":
                event("enter", at)
                v = ev(f, x[1], env, at)
                event("select", at)
                s = next((b for n, b in x[3] if n == v[2]), x[4])
                continue
            if k == "call":
                got = [ev(f, a, env, (A + i, O + 1, Q, P)) for i, a in enumerate(x[2])]
                event("call", at, len(got))
                activation[0] += 1
                f = x[1]
                env = {f + "." + p: v for p, v in zip(defs[f]["parameters"], got)}
                s = defs[f]["root"]
                continue
            if k == "tuple":
                got = tuple(ev(f, a, env, (A, O, Q + i, P + 1)) for i, a in enumerate(x[1]))
                event("tuple", at, len(got)); return got
            parts = x[2] if k == "prim" else [x[1]] if k == "length" else x[1:3]
            got = [ev(f, a, env, (A, O, Q + i, P + 1)) for i, a in enumerate(parts)]
            if k == "get":
                event("get", at); return got[0][got[1]]
            if k == "length":
                event("length", at); return len(got[0])
            a, b = got
            if x[1] == "compare":
                p, q = bits(a), bits(b)
                event("compare", at, 0, 0 if p != q else 2 * (p - (a ^ b).bit_length() + 1 if a != b else p))
                return ("case", "order", 0 if a < b else 1 if a == b else 2, ())
            event(x[1], at, 0, bits(a) + bits(b))
            return a + b if x[1] == "add" else max(0, a - b)
    e = d["program"]["entry"]
    event("entry", (0, 0, 0, 0))
    ev(e, defs[e]["root"], {e + "." + defs[e]["parameters"][0]: value(d["admissions"][d["offered"][0]])}, (0, 0, 0, 0))


def features(kind, A, O, Q, P, own, read, o, a):
    c = o + 2 * a
    return [*(k == kind for k in KINDS), A, O, Q, P, own, A * c, Q * c, read if kind in ("add", "sub") else 0, read if kind == "compare" else 0, o, a, own * c]


def context(d):
    c = d["context"]
    return len(json.dumps(c, separators=(",", ":"))) + len(json.dumps(d["selection"], separators=(",", ":")))


def predict(d, k):
    total, count, weights = [0.0], [0], [k["w"][n] for n in NAMES]
    memo = {}

    def line(*x):
        if x not in memo:
            memo[x] = sum(w * v for w, v in zip(weights, features(*x)))
        total[0] += memo[x]; count[0] += 1
    walk(d, line)
    return total[0] + count[0] * context(d) + k["last"], count[0]


if __name__ == "__main__":
    if sys.argv[1] == "fit":
        import numpy, rig
        X, Y, last = [], [], []
        for kind, n in SMALL:
            d = programs.make(kind, n)
            got, rows = [], []
            rig.evaluator(programs.raw(d), f=lambda l: got.append(len(l) + 1))
            walk(d, lambda *x: rows.append(features(*x)))
            assert len(rows) == len(got) - 1, (kind, n, len(rows), len(got))
            step = max(1, len(rows) // 1500)
            X += rows[::step]; Y += [g - context(d) for g in got[:-1:step]]; last.append(got[-1])
        X, Y = numpy.array(X, float), numpy.array(Y, float)
        w = numpy.linalg.lstsq(X, Y, rcond=None)[0]
        off = X @ w - Y
        print("lines", len(Y), "worst line %.0f bytes off, typical %.0f of %.0f" % (abs(off).max(), abs(off).mean(), Y.mean()))
        k = dict(w={n: round(float(v), 1) for n, v in zip(NAMES, w)}, last=sum(last) // len(last))
        (HERE / "formula.json").write_text(json.dumps(k, indent=1) + "\n")
        print(k)
    else:
        k = json.loads((HERE / "formula.json").read_text())
        for i in range(2, len(sys.argv), 3):
            kind, n, true = sys.argv[i], int(sys.argv[i + 1]), int(sys.argv[i + 2])
            p, c = predict(programs.make(kind, n), k)
            print("%-7s %6d  events and structures %7d  predicted %13.0f  measured %13d  off by %+.2f%%" % (kind, n, c, p, true, 100 * (p - true) / true))
