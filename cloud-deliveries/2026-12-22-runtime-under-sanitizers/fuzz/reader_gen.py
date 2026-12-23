"""Offers that vary by structure, and what the reader must say about any text.

documents(edition, r) gives (program number, bytes) without end. expected(edition, bytes, k) gives the class of the answer, made from the grammar
and the rules of the catalogue as the editions state them, not from the C text:
  ("envelope",)            the text is no offer
  ("image or offer",)      an offer, but not for this image
  ("catalogue", {...})     each fault that the catalogue has; the reader names one of them
  ("run",)                 none of these
  ("run, but a literal has no entry",)   E1 has no check for it"""
import json, re, sys
import build
import lab

sys.set_int_max_str_digits(0)


class Obj(list):
    """The members of an object in order. A name can stand twice."""
    def get(self, k):
        return next((v for n, v in self if n == k), None)
    def put(self, k, v):
        for i, (n, _) in enumerate(self):
            if n == k:
                self[i] = (n, v)
                return
        self.append((k, v))


class Text(str):
    """Written as it stands: a numeral, null, or anything wrong."""


def load(raw):
    return json.loads(raw, object_pairs_hook=Obj, parse_int=Text)


def write(x, gap=lambda: ""):
    g = gap
    if isinstance(x, Text):
        return g() + x + g()
    if isinstance(x, str):
        return g() + json.dumps(x, ensure_ascii=False) + g()
    if x is None:
        return g() + "null" + g()
    if isinstance(x, int):
        return g() + str(x) + g()
    if isinstance(x, Obj):
        return g() + "{" + ",".join(write(k, g) + ":" + write(v, g) for k, v in x) + (g() if not x else "") + "}" + g()
    return g() + "[" + ",".join(write(v, g) for v in x) + (g() if not x else "") + "]" + g()


_info = {}


def info(edition):
    """For each program: the start, its offers, its literals' labels."""
    if edition not in _info:
        out = []
        for name, raw in build.programs(edition):
            start = json.loads(raw)
            c = lab.units_of(raw)[0]["program.c"].decode()
            nodes = re.findall(r'^\{"((?:[^"\\]|\\.)*)","(?:[^"\\]|\\.)*",(NULL|"(?:[^"\\]|\\.)*"),([A-Z]+),.*?"((?:[^"\\]|\\.)*)"', c[c.index("node nodes[]="):], re.M)
            literals = [json.loads(n[1]) for n in nodes if n[1] != "NULL"]
            sites = [(n[3], n[0], n[2]) for n in nodes]
            offer = lab.offer_of(raw, "ordinary", True)[:-1]
            out.append(dict(name=name, offer=offer, start=start, literals=literals, sites=sites, base=load(offer),
                            declared=[(n, str(v)) for n, v in (start["declarations"].items() if type(start["declarations"]) is dict else start["declarations"])]))
        _info[edition] = out
    return _info[edition]


# ---------------------------------------------------------------- the grammar

_BLANK = {1: "", 2: " \t\r", 3: " \t\r"}


def tree(edition, data):
    """The strict tree of the text, or None. Naturals are Text, strings str, objects Obj."""
    try:
        s = data.decode("utf-8")
    except UnicodeDecodeError:
        return None
    blank = _BLANK[edition]
    escape = r'|\\["\\/bfnrt]|\\u[0-9a-fA-F]{4}' if edition == 1 else ""
    token = re.compile(r'"(?:[^"\\\x00-\x1f]' + escape + r')*"|0|[1-9][0-9]*|[\[\]{},:]|null')
    tokens, at = [], 0
    while True:
        while at < len(s) and s[at] in blank:
            at += 1
        if at == len(s):
            break
        m = token.match(s, at)
        if not m:
            return None
        t = m.group()
        if t[0] == '"':
            t = json.loads(t) if edition == 1 else t[1:-1]
            if any(0xD800 <= ord(c) <= 0xDFFF or c == "\0" for c in t):
                return None
            tokens.append(("s", t))
        elif t[0].isdigit():
            if m.end() < len(s) and s[m.end()].isdigit() and s[m.end()].isascii():
                return None
            tokens.append(("n", Text(t)))
        else:
            tokens.append((t, None))
        at = m.end()
    tokens.append(("end", None))
    stack, i = [], 0  # no recursion: a text can nest deeply
    done = None
    while True:  # one value starts here
        k, v = tokens[i]; i += 1
        if k in "sn" and k != "null":
            value = v
        elif k == "null":
            value = None
        elif k == "[":
            if tokens[i][0] == "]":
                i += 1; value = []
            else:
                stack.append(["[", [], None]); continue
        elif k == "{":
            if tokens[i][0] == "}":
                i += 1; value = Obj()
            else:
                if tokens[i][0] != "s" or tokens[i + 1][0] != ":":
                    return None
                stack.append(["{", Obj(), tokens[i][1]]); i += 2; continue
        else:
            return None
        while stack:  # the value is whole: put it where it belongs
            kind, items, name = stack[-1]
            items.append(value if kind == "[" else (name, value))
            k = tokens[i][0]; i += 1
            if k == ",":
                if kind == "{":
                    if tokens[i][0] != "s" or tokens[i + 1][0] != ":":
                        return None
                    stack[-1][2] = tokens[i][1]; i += 2
                break
            if k != ("]" if kind == "[" else "}"):
                return None
            stack.pop(); value = items
        else:
            done = value
            return (done,) if tokens[i][0] == "end" else None


def S(x): return type(x) is str
def N(x): return type(x) is Text
def triple(x): return type(x) is list and len(x) == 3 and S(x[0]) and S(x[1]) and N(x[2])


def members(x, needed, optional=()):
    if type(x) is not Obj:
        return False
    names = [n for n, _ in x]
    return len(set(names)) == len(names) and set(needed) <= set(names) <= set(needed) | set(optional)


def entry(edition, v):
    if N(v):
        return True
    if type(v) is not list or edition == 1 or not v or not S(v[0]):
        return False
    if v[0] == "tuple":
        return len(v) == 2 and type(v[1]) is list and all(S(x) for x in v[1])
    if edition == 3 and v[0] == "natural":
        return len(v) == 3 and N(v[1]) and S(v[2]) and re.fullmatch("0|[01]*1", v[2]) is not None and v[1] == str(len(v[2]))
    return edition == 3 and v[0] == "case" and len(v) == 5 and S(v[1]) and N(v[2]) and N(v[3]) and S(v[4])


def envelope(edition, d):
    keyed = ("fixture_key", "reading", "statement")
    base = ["batch", "start", "context", "pool", "admissions", "offered", "grant", "declarations", "selection", "format", "subject", "observer"]
    if edition == 3:
        base.append("builtin_pool")
    if not members(d, base, keyed if edition == 1 else ()):
        return False
    here = {n for n, _ in d}
    if edition == 1 and here & set(keyed) and not set(keyed) <= here:
        return False
    if not all(S(d.get(k)) for k in ("batch", "start", "format", "subject", "observer")) or d.get("format") != "M2-offer-1":
        return False
    if "reading" in here:
        st = d.get("statement")
        if not S(d.get("fixture_key")) or d.get("reading") != "metered":
            return False
        if st is not None and not (members(st, ("text", "accept", "reject")) and S(st.get("text")) and N(st.get("accept")) and N(st.get("reject")) and st.get("accept") != st.get("reject")):
            return False
    c = d.get("context")
    names = ("admission", "admission_map", "build", "export", "program", "scope")
    if not members(c, names + ("descriptors", "schedule")) or not all(S(c.get(k)) for k in names):
        return False
    if not members(c.get("descriptors"), ("canonical", "hash", "profile")) or not all(S(v) for _, v in c.get("descriptors")):
        return False
    s = c.get("schedule")
    if not S(s) and (edition == 2 or not (members(s, ("after", "cause", "selection")) and S(s.get("after")) and S(s.get("cause")) and triple(s.get("selection")))):
        return False
    if type(d.get("pool")) is not Obj or not all(entry(edition, v) for _, v in d.get("pool")):
        return False
    if type(d.get("admissions")) is not Obj or not all(S(v) for _, v in d.get("admissions")):
        return False
    if edition == 1 and any(len({n for n, _ in d.get(k)}) != len(d.get(k)) for k in ("pool", "admissions")):
        return False
    o, w = d.get("offered"), d.get("declarations")
    if type(o) is not list or len(o) != 1 or not S(o[0]) or not triple(d.get("selection")):
        return False
    if not members(d.get("grant"), (), ("W", "C")) or not all(N(v) for _, v in d.get("grant")):
        return False
    if edition < 3:
        return type(w) is Obj and not w
    if type(w) is Obj:
        if not all(N(v) for _, v in w):
            return False
    elif type(w) is not list or not all(type(p) is list and len(p) == 2 and S(p[0]) and N(p[1]) for p in w):
        return False
    b = d.get("builtin_pool")
    return type(b) is list and all(S(x) for x in b)


def faults(edition, d, literals):
    """The faults of the catalogue."""
    pool, bad = d.get("pool"), set()
    names = {}
    for n, v in pool:
        if n in names:
            bad.add("catalogue: a label occurs twice")
        names.setdefault(n, v)
    if len({n for n, _ in d.get("admissions")}) != len(d.get("admissions")):
        bad.add("catalogue: a handle occurs twice")
    if any(v not in names for _, v in d.get("admissions")):
        bad.add("catalogue: a handle names no entry")
    if any(v not in names for v in literals):
        bad.add("catalogue: a literal names no entry")
    if edition == 3 and any(v not in names for v in d.get("builtin_pool")):
        bad.add("catalogue: a reserved label names no entry")
    def slots(v):
        return [] if N(v) or v[0] == "natural" else v[1] if v[0] == "tuple" else [v[4]]
    number, table, state = {}, {}, {}
    for root in names:
        stack = [(root, 0)] if root not in state else []
        state.setdefault(root, "open")
        while stack:
            n, i = stack.pop()
            v = names[n]
            s = slots(v)
            if i < len(s):
                stack.append((n, i + 1))
                if s[i] not in names:
                    bad.add("catalogue: a slot names no entry")
                elif state.get(s[i]) == "open":
                    bad.add("catalogue: an entry contains itself")
                elif s[i] not in state:
                    state[s[i]] = "open"; stack.append((s[i], 0))
                continue
            state[n] = "done"
            if any(x not in number for x in s):
                number[n] = ("no content", n)
                continue
            if N(v) or v[0] == "natural":
                content = ("natural", int(v) if N(v) else int(v[2][::-1], 2))
            else:
                content = (v[0], *(v[1:4] if v[0] == "case" else ()), tuple(number[x] for x in s))
            if content in table:
                bad.add("catalogue: two entries hold one value")
            number[n] = table.setdefault(content, n)
    return bad


def expected(edition, data, k):
    if not data or len(data) > 7999999:
        return ("envelope",)
    t = tree(edition, data)
    if t is None or not envelope(edition, t[0]):
        return ("envelope",)
    d, p = t[0], info(edition)[k]
    c, s = d.get("context"), d.get("context").get("schedule")
    known = [(f, o) for f, o, op in p["sites"] if op not in ("LET", "ANALYSIS")]
    ok = d.get("subject") == p["base"].get("subject") and c.get("descriptors").get("canonical") == "K0" and c.get("descriptors").get("hash") == "H0"
    ok = ok and c.get("descriptors").get("profile") == p["start"]["context"]["descriptors"]["profile"] and d.get("observer") in ("ordinary", "linked-exact")
    if edition > 1:
        ok = ok and c.get("export") == "b" and c.get("scope") == "serial-root"
    if edition == 3:
        w = d.get("declarations")
        ok = ok and [tuple(x) for x in w] == p["declared"]
    if S(s):
        ok = ok and s == "no-external-interruption"
    else:
        after = ("before-quote",) if edition == 1 else ("before-quote", "hold", "commit")
        ok = ok and s.get("after") in after and s.get("selection")[2] != "0" and tuple(s.get("selection")[:2]) in known and (edition == 3 or d.get("reading") is not None)
    if not ok:
        return ("image or offer",)
    if edition == 1:
        values = [v for _, v in d.get("pool")]
        inputs = [v for n, v in d.get("admissions") if n == d.get("offered")[0]]
        names = {n for n, _ in d.get("pool")}
        if len(set(values)) != len(values) or (inputs and inputs[-1] not in names):
            return ("catalogue", {"catalogue"})
        return ("run",) if set(p["literals"]) <= names else ("run, but a literal has no entry",)
    bad = faults(edition, d, p["literals"])
    return ("catalogue", bad) if bad else ("run",)


# ---------------------------------------------------------------- the variations

BIG = [0, 1, 2, 3, 2**32 - 1, 2**32, 2**64 - 1, 2**64, 2**64 - 2, 2**63, 10**19, 10**20, 10**40, 2**512 - 1]


def numeral(r, most=700):
    return r.choice((r.choice(BIG), r.randrange(8), r.getrandbits(r.randint(1, 70)), r.getrandbits(r.randint(1, most)), 2**r.randint(1, most) - 1))


def label(r, some):
    return r.choice((r.choice(some), r.choice(some), "x%d" % r.randrange(40), "", "é", "\U0001f600", "option", "natural-zero", "empty-tuple", "a" * r.randint(1, 300), "\x7f", "none"))


def new_entry(r, edition, some, declared, wrong):
    kind = r.random()
    if edition == 1 or kind < .3:
        return Text(numeral(r))
    if edition == 3 and kind < .5:
        n = numeral(r); d = f"{n:b}"[::-1]; w = len(d)
        if r.random() < wrong:
            w += r.choice((1, -1, 100)); d = r.choice((d, d + "0", "", d[:-1] + "2"))
        return ["natural", Text(w), d]
    if edition == 3 and kind < .75:
        name, count = r.choice([("option", 2), ("order", 3), ("truth", 2), *[(n, int(c)) for n, c in declared]])
        j = r.randrange(count) if count else 0
        if r.random() < wrong:
            name, count, j = r.choice(((name, count + 1, j), (name, count, count), (name, count, numeral(r)), ("undeclared", 3, 1), (name, numeral(r), numeral(r))))
        return ["case", name, Text(count), Text(j), r.choice(some)]
    n = r.choice((0, 1, 2, 3, r.randrange(12), r.randrange(80)))
    return ["tuple", [r.choice(some) for _ in range(n)]]


def pool(r, edition, d, declared):
    p, wrong = d.get("pool"), r.choice((0, 0, .1, .4))
    names = [n for n, _ in p] or ["v0"]
    how = r.random()
    for _ in range(r.choice((0, 1, 2, 5, r.randrange(30)))):
        n = "n%d" % len(p) if r.random() > wrong else label(r, names)
        p.append((n, new_entry(r, edition, names, declared, wrong)))
        names.append(n)
    if edition > 1 and r.random() < .15:                     # a deep chain, perhaps a cycle, written upwards or downwards
        k = r.choice((3, 50, 700)); first = r.choice(names)
        chain = [("c%d" % i, ["tuple", ["c%d" % (i - 1) if i else first] * r.choice((1, 1, 2))]) for i in range(k)]
        if r.random() < .3:
            chain[0] = ("c0", ["tuple", ["c%d" % r.randrange(k)]])
        p.extend(chain if r.random() < .5 else chain[::-1])
        names.append("c%d" % (k - 1))
    if p and how < .5:                                       # another value for an entry that the program uses
        i = r.randrange(len(p)); p[i] = (p[i][0], new_entry(r, edition, names if r.random() < wrong else [n for n, _ in p[:i]] or names, declared, wrong))
    if p and r.random() < wrong:
        i = r.randrange(len(p)); how = r.randrange(4)
        if how == 0: del p[i]
        elif how == 1: p.append(p[i])
        elif how == 2: p.append(("same", p[i][1]))
        else: r.shuffle(p)
    a = d.get("admissions")
    if r.random() < .5:
        a.put(d.get("offered")[0], r.choice(names))
    for _ in range(r.choice((0, 0, 1, 3))):
        a.append((label(r, names) if r.random() < wrong else "h%d" % (len(a) + 5), r.choice(names) if r.random() >= wrong else "nowhere"))
    if edition == 3:
        b = d.get("builtin_pool")
        for _ in range(r.choice((0, 0, 1, 4))):
            b.append(r.choice(names) if r.random() >= wrong else "nowhere")


def document(edition, r, k=None):
    k = r.randrange(len(info(edition))) if k is None else k
    p = info(edition)[k]
    d = load(p["offer"])
    if r.random() < .8: pool(r, edition, d, p["declared"])
    if r.random() < .6:
        g = Obj((n, Text(r.choice((numeral(r), r.randrange(300), r.randrange(300), 10**6)))) for n in "WC" if r.random() < .97)
        if r.random() < .3: g.reverse()
        d.put("grant", g)
    d.put("observer", r.choice(("ordinary", "linked-exact", "linked-exact")) if r.random() < .98 else label(r, ["Ordinary"]))
    f, o, _ = r.choice(p["sites"])
    if r.random() < .5: d.put("selection", [r.choice((f, f, f, label(r, [f]))), r.choice((o, o, o, "entry", label(r, [o]))), Text(r.choice((0, 1, 1, 1, 2, numeral(r))))])
    if edition != 2 and r.random() < .25:
        d.get("context").put("schedule", Obj([("selection", [f, r.choice((o, o, o, "zz")), Text(r.choice((1, 1, 2, 0, numeral(r))))]), ("after", r.choice(("before-quote", "before-quote", "hold", "commit", "x"))), ("cause", label(r, ["cause"]))]))
    if r.random() < .2:
        c = d.get("context"); c.put(r.choice(("admission", "admission_map", "build", "program", "scope", "export", "schedule")), label(r, ["b", "serial-root"]))
    if r.random() < .1: d.put(r.choice(("batch", "start")), label(r, ["B"]) * r.randint(1, 60))
    if edition == 1 and r.random() < .2:
        d.put("fixture_key", "k"); d.put("reading", "metered")
        d.put("statement", r.choice((None, Obj([("text", label(r, ["t"])), ("accept", Text(numeral(r))), ("reject", Text(numeral(r)))]))))
    if edition == 1 and r.random() < .15:                    # strings that need escapes, in and out
        odd = "".join(r.choice('"\\/\b\f\n\r\t\x01\x1f\x7f é\U0001f600a') for _ in range(r.randint(1, 30)))
        n = r.choice(("batch", "start", "program", "build", "offered", "cause"))
        if n in ("batch", "start"): d.put(n, odd)
        elif n == "offered":
            d.put(n, [odd]); d.get("admissions").append((odd, d.get("pool")[0][0] if d.get("pool") else "none"))
        elif n == "cause" and not S(d.get("context").get("schedule")): d.get("context").get("schedule").put(n, odd)
        else: d.get("context").put(n if n != "cause" else "scope", odd)
    if edition == 3 and r.random() < .05: d.put("declarations", r.choice((Obj(), [], Obj([("a", Text(2))]), [["a", Text(2)], ["a", Text(2)]])))
    if r.random() < .1: r.shuffle(d)
    return k, d


def spoil(r, s):
    """A small wrong in the text of a good offer. It can be harmless too."""
    how, i = r.randrange(12), r.randrange(len(s))
    byte = lambda b: s[:i] + b + s[i:]
    if how == 0: return byte(r.choice((b" ", b"\t", b"\r", b"\n", b"\0", b"\x1f", b"\x0b", b"\xc2\xa0")))
    if how == 1: return byte(r.choice((b"\x80", b"\xc0\x80", b"\xc1\xbf", b"\xe0\x9f\xbf", b"\xed\xa0\x80", b"\xf0\x8f\xbf\xbf", b"\xf4\x90\x80\x80", b"\xf5\x80\x80\x80", b"\xc3", b"\xe2\x82", b"\xf0\x9f\x98", b"\xef\xbb\xbf", b"\xe2\x82\xac", b"\xf4\x8f\xbf\xbf", b"\x7f")))
    if how == 2:
        q = [m.end() for m in re.finditer(rb'[:,\[]"', s)] or [i]; j = r.choice(q)
        return s[:j] + r.choice((b"\\n", b"\\u0041", b"\\u0000", b"\\ud800", b"\\ud83d\\ude00", b"\\ud83d\\u0041", b"\\udc00", b"\\x", b"\\u12", b"\\u00e9", b"\\/", b"\\\"", b"\\\\", b"\\uD83D", b"\\ud83dxx")) + s[j:]
    if how == 3:
        q = [m.start() for m in re.finditer(rb"(?<![\w\"])[0-9]+(?![\w\"])", s)] or [i]; j = r.choice(q)
        return s[:j] + r.choice((b"0", b"00", b"-", b"+", b" ", b"1.", b"1e")) + s[j:]
    if how == 4: return s + r.choice((b" ", b"\r", b"x", b"{}", b"\0", b",", b"\n", b"}"))
    if how == 5: return r.choice((b" ", b"\t", b"\xef\xbb\xbf", b"\n", b"[")) + s
    if how == 6: return s[:i]
    if how == 7: return s[:i] + s[i + 1:]
    if how == 8: return s[:i] + bytes([r.randrange(256)]) + s[i + 1:]
    if how == 9: return re.sub(rb":(\d+)", lambda m: b":" + b"[" * r.choice((1, 65, 2000)) + m[1] + b"]" * 65, s, count=1)
    if how == 10: return s.replace(b",", b",,", 1) if r.random() < .5 else s.replace(b"}", b",}", 1)
    m = r.choice(list(re.finditer(rb'"(\w+)":("[^"]*"|\d+)', s)) or [None])
    if not m: return s
    return s[:m.end()] + b"," + m[0] + s[m.end():]


def documents(edition, r):
    while True:
        k, d = document(edition, r)
        loose = r.random() < .1
        s = write(d, (lambda: r.choice(("", "", "", " ", "\t", "\r", "  "))) if loose else (lambda: "")).encode()
        for _ in range(r.choice((0, 0, 0, 1, 1, 2))):
            s = spoil(r, s) or s
        yield k, s


def seeds(edition, folder, count):
    import random
    r = random.Random(f"seeds {edition}")
    source = documents(edition, r)
    n = 0
    while n < count:
        k, s = next(source)
        if len(s) < 4500:
            (folder / f"made-{n}").write_bytes(s); n += 1
