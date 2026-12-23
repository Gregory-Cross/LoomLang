"""Binds the sentences of a page of edition 3 to the documents that test them.

  python3 -B faults.py FOLDER PAGE OUT.jsonl

FOLDER is a test set: sentences.py, sentences.jsonl, expected.jsonl, documents/ and records.jsonl.gz, else records-decided.jsonl.gz. An answer of
expected.jsonl stands under r["decided"][observer] or r["answers"][observer].
OUT gets a row for each sentence of PAGE: the rows of sentences.jsonl that still fit, unchanged, and those of the table below, which goes first.

A row of the table has a section, the beginning of the sentence, and either a word of WHY in sentences.py or faults. A fault changes the output of
a program as a program would print it that breaks this sentence: the lines of a record, or the words of a refusal, where None means that the
program runs the start instead. A document notices a fault when the bytes of its record change, or its words, under one of the two observers.
A sentence has tests only when each of its faults is noticed; the documents chosen notice all of them together, few and small ones first.
Otherwise the row is written with empty `tests`, which sentences.py reports as "no test".
Exit 0: every sentence has a row and every fault is noticed. Exit 1: some fault is noticed by none (named), or a sentence of the page is in no table."""
import collections, gzip, hashlib, importlib.util, json, multiprocessing, pickle, sys
from pathlib import Path

sys.dont_write_bytecode = True
MOST, LITTLE, STEPS = 6, 40000, 200000                                         # documents in a row; bytes of a record that isn't long; steps of a search
parse = lambda text: [json.loads(x) for x in text[:-1].split("\n")]
printed = lambda lines: "".join(json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n" for x in lines)


# ---------------------------------------------------------------- the stored answers
class Record:
    """text: the record, or the words of a refusal"""

    def __init__(self, name, observer, refusal, text, doc):
        self.name, self.observer, self.refusal, self.text, self.doc = name, observer, refusal, text, doc
        self._run = None

    @property
    def run(self):                                             # which values are equal, alive or dead: the reckoner of truth.py knows
        if self._run is None:
            import truth
            self._run = truth.Run(self.doc, self.observer)
            self._run.run()
        return self._run


def load(folder):
    path = folder / "records.jsonl.gz"
    if not path.exists():
        path = folder / "records-decided.jsonl.gz"

    def document(name):
        try:
            return json.loads((folder / "documents" / (name + ".json")).read_text(encoding="utf-8"))
        except ValueError:
            return None                                        # a document of the reader that isn't JSON
    records, refusals, answers = [], [], {}
    with gzip.open(path, "rt", encoding="utf-8", newline="\n") as f:
        for line in f:
            name, observer, text = json.loads(line)
            records.append(Record(name, observer, False, text, document(name)))
    for line in open(folder / "expected.jsonl", encoding="utf-8"):
        r = json.loads(line)
        for observer, a in (r.get("answers") or r["decided"]).items():
            answers[r["name"], observer] = a
            if a["exit"] == 2:
                refusals.append(Record(r["name"], observer, True, a["words"], document(r["name"])))
    for r in records:                                          # the records are those that the set stands by
        if hashlib.sha256(r.text.encode()).hexdigest() != answers.pop((r.name, r.observer))["sha256"]:
            raise SystemExit("the record of %s, %s, isn't the one of expected.jsonl" % (r.name, r.observer))
    if any(a["exit"] != 2 for a in answers.values()):
        raise SystemExit("a record is missing")
    return records, refusals


# ---------------------------------------------------------------- the parts of a record
KEYS = {"let_site": "site", "subject_site": "site", "analysis_site": "site", "body": "site", "paid_event": "paid", "commit": "paid",
        "initializer_paid_event": "paid", "argument_paid_event": "paid", "header": "header", "subject_header": "header", "contribution_reads": "contribution",
        "digit_reads": "digit", "result_source": "result", "fragments": "fragment", "prepayment": "ready", "ready_arguments": "ready",
        "operand_headers": "opheader", "operands": "operand", "pending_arguments": "callframe", "pending_primitives": "primframe",
        "pending_construction": "consframe", "substitution": "row", "discarded_bindings": "row", "rejected": "rejected", "selected": "selected",
        "bindings": "parameter", "binding": "binding", "width_evidence": "evidence", "symbolic_deficit": "symbolic", "primitive": "primitive",
        "order_witness": "witness", "publication": "publication", "source": "source", "selection": "selection", "payload_source": "payload",
        "private_projection_accesses": "look", "projection": "projection", "stop": "stop"}


class Parts(collections.defaultdict):
    """the objects of a record by their part: parts["paid"] are all paid events, and so on"""

    def __init__(self, lines=()):
        super().__init__(list)
        self.lines = lines
        for line in lines:
            self["line"].append(line)
            self[line.get("event") or line.get("transition") or line["kind"]].append(line)
            if "event" in line:
                self["event"].append(line)
            elif "transition" in line:
                self["structure"].append(line)
            self.walk(line, None)

    def __reduce__(self):
        return (Parts, (), {"lines": self.lines}, None, iter(self.items()))

    def walk(self, o, up):
        for k, v in o.items():
            if k in ("start_context", "report"):
                continue
            for x in v if type(v) is list else (v,):
                if type(x) is not dict:
                    continue
                part = KEYS.get(k)
                if "origin" in x and x["origin"] == "Q-CaseNone":
                    part = "origin"
                elif k == "subject_origin":
                    part = "paid"
                elif k == "site":
                    part = "site"
                elif k == "completed":
                    part = "completed" if "event" in o else "argument"
                elif k == "accesses":
                    part = "headlook" if x["phase"] == "RuleSelection" else "looked"
                elif part is None and k.endswith("_price"):
                    part = "price"
                if part:
                    self[part].append(x)
                    if part == "fragment":
                        self["fragment " + x["phase"]].append(x)
                self.walk(x, o)


Line = lambda parts: parts.lines


def fragment(e, phase):
    return next((f for f in e["fragments"] if f["phase"] == phase), None)


def paid(e):
    return e["phase"] == "Commit"


def natural(x):
    return x["kind"] == "natural"


def heads(e):
    q = fragment(e, "Quote")
    return q.get("operand_headers", []) if q else []


def sized(e):
    """Add or Sub on two naturals, quoted"""
    return e["event"] in ("add", "sub") and bool(heads(e)) and all(map(natural, heads(e)))


def row_of(e):
    """the price row of a quoted event"""
    h, n = [x["kind"] for x in heads(e)], e["event"]
    if n in ("add", "sub"):
        return n + (".natural" if sized(e) else ".wrong-kind")
    if n == "compare":
        return "compare.wrong-kind" if h != ["natural"] * 2 else "compare.same-width" if len({x["width"] for x in heads(e)}) == 1 else "compare.different-width"
    if n == "length":
        return "length.tuple" if h == ["tuple"] else "length.wrong-kind"
    if n == "get":
        return "get.wrong-kind" if h != ["tuple", "natural"] else "get.inside" if (fragment(e, "PositionCheck") or {"in_range": True})["in_range"] else "get.outside"
    return {"entry": "top.entry", "literal": "literal.read", "local": "local.read", "call": "call.ordinary", "tuple": "tuple.form", "case": "case.form"}[n]


FORMATIONS = ("add.natural", "sub.natural", "length.tuple", "tuple.form", "case.form", "compare.same-width", "compare.different-width")
quoted = lambda e: bool(e["fragments"])
stages = lambda e: [f for f in (fragment(e, "Stage"), (fragment(e, "Commit") or {}).get("publication")) if f]
makes = lambda e: paid(e) and row_of(e) in FORMATIONS
stopped = lambda e, after: e["terminal"].get("stop", {}).get("after") == after
refused = lambda e: "axis" in e["terminal"].get("stop", {})


def other(v):
    """another value of the same kind"""
    if v is None or type(v) is bool:
        return not v
    if type(v) is int:
        return v + 1
    if type(v) is str:
        return v + "'"
    if type(v) is list:
        return v[:-1] + [other(v[-1])] if v else [0]
    return dict({k: v[k] for k in list(v)[1:]}, other=0)


# ---------------------------------------------------------------- faults
class Fault:
    """change(parts, record) for a record; one=(parts, change of one object, when) says the same for faults that change objects one by one"""

    def __init__(self, name, change, refusal=False, one=None):
        self.name, self.change, self.refusal, self.one = name, change, refusal, one

    def broken(self, text, doc, record=None, parts=None):
        """what the broken program prints, or None when it prints the same"""
        record = record or Record("", "ordinary", self.refusal, text, doc)
        if self.refusal:
            out = self.change(record)
            return None if out == text else out or "(it runs)"
        parts = parts or Parts(parse(text))
        out = self.change(parts, record)
        out = out if type(out) is str else printed(parts.lines)
        return None if out == text else out


def F(name, change):
    """a fault that needs the parts only"""
    return Fault(name, lambda p, r: change(p))


def each(part, name, change, when=None):
    """change every object of a part"""
    names = (part,) if type(part) is str else part

    def run(p, r):
        for o in [o for x in names for o in p[x]]:
            if when is None or when(o):
                change(o)
    return Fault(name, run, one=(names, change, when))


def out(part, member, when=None, note=""):
    return each(part, "%s left out%s" % (member, note), lambda o: o.pop(member, None), when)


def put(part, member, value, when=None, name=None):
    """the member with value(object), if it is there"""
    def change(o):
        if member in o:
            o[member] = value(o)
    return each(part, name or member + " changed", change, when)


def add(part, member, value, when=None, name=None):
    def change(o):
        if member not in o:
            o[member] = value(o) if callable(value) else value
    return each(part, name or member + " added", change, when)


def members(part, names, when=None, note=""):
    """each member left out, and with another value"""
    made = []
    for n in names.split():
        made += [out(part, n, when, note), put(part, n, lambda o, n=n: other(o[n]), when, "%s with another value%s" % (n, note))]
    return made


def ev(name, change, when=None):
    return each("event", name, change, when)


def of(event, *whens):
    return lambda e: e["event"] in event.split() and all(w(e) for w in whens)


def in_stage(name, change, when):
    """change the Stage fragment and the publication of the events for which when holds"""
    def run(e):
        for f in stages(e):
            change(f)
    return ev(name, run, lambda e: paid(e) and when(e))


def stage_members(names, when, note=""):
    made = []
    for n in names.split():
        made += [in_stage("%s left out%s" % (n, note), lambda f, n=n: f.pop(n, None), when),
                 in_stage("%s with another value%s" % (n, note), lambda f, n=n: f.update({n: other(f[n])}) if n in f else None, when)]
    return made


def is_row(*rows):
    return lambda e: quoted(e) and row_of(e) in rows


def cut_fragment(phase, when=None):
    def change(e):
        e["fragments"] = [f for f in e["fragments"] if f["phase"] != phase]
    return ev("without " + phase, change, when)


def rename(p, name):
    """name(reference) for every reference of a record; None leaves it"""
    def value(v):
        if type(v) is list:
            if len(v) == 2 and v[0] in ("formed", "canonical", "builtin") and type(v[1]) in (int, str):
                new = name(tuple(v))
                return v if new is None else new
            return [value(x) for x in v]
        if type(v) is dict:
            return {k: value(x) for k, x in v.items()}
        return v
    for line in p.lines:
        for k in line:
            line[k] = value(line[k])


def names(title, choose):
    """choose(k, twin, event) gives the name that the k-th formation takes instead of a new number, or None. Numbers go on without it."""
    def run(p, r):
        new, n, made = {}, 0, [e for e in p["event"] if makes(e)]
        if not made:
            return
        for k, e in enumerate(made, 1):
            name = choose(k, r.run.twins[k - 1], e)
            if name is None:
                n += 1
                name = ["formed", n]
            elif type(name) is list and name[0] == "formed":
                name = new[name[1]]
            new[k] = name
        rename(p, lambda ref: new[ref[1]] if ref[0] == "formed" else None)
    return Fault(title, run)


def moved(title, event):
    """each event of this kind moves the counter too"""
    def run(p, r):
        new, n, k = {}, 0, 0
        for e in p["event"]:
            if makes(e):
                k, n = k + 1, n + 1
                new[k] = ["formed", n]
            elif event(e):
                n += 1
        rename(p, lambda ref: new.get(ref[1]) if ref[0] == "formed" else None)
    return Fault(title, run)


def reprice(title, when, work=0, construction=0):
    """these events cost more: their own numbers, and what is left afterwards"""
    def run(p, r):
        W = C = 0
        for line in p.lines:
            for k in ("balances_before", "settled", "available"):
                if k in line:
                    line[k] = [line[k][0] - W, line[k][1] - C]
            if "event" in line and quoted(line) and when(line):
                w, c = work(line) if callable(work) else work, construction
                plus = lambda q: q and [q[0] + w, q[1] if q[1] is None else q[1] + c]
                line["requested"] = plus(line["requested"])
                fragment(line, "Quote")["requested"] = plus(fragment(line, "Quote")["requested"])
                if paid(line):
                    W, C = W + w, C + c
                    for k in ("attempted_debit", "event_debit", "latest_debit"):
                        line[k] = plus(line[k])
                    line["settled"] = [line["settled"][0] - w, line["settled"][1] - c]
                    fragment(line, "Commit")["debit"] = line["attempted_debit"]
                    fragment(line, "FullHold")["pair"] = line["attempted_debit"]
            if "committed_pair" in line:
                line["committed_pair"] = [line["committed_pair"][0] + W, line["committed_pair"][1] + C]
    return Fault(title, run)


def refuses(name, change):
    """change(words, document) gives the new words, or None when the program runs the start"""
    return Fault(name, lambda r: change(r.text, r.doc) if type(r.doc) is dict else r.text, refusal=True)


def accepts(name, *parts, when=None):
    """a program that runs what is refused with these words"""
    return refuses("runs " + name, lambda w, d: None if all(x in w for x in parts) and (when is None or when(d)) else w)


FAULTS, TABLE = [], []


def row(section, begin, *faults):
    flat, todo = [], list(faults)
    while todo:
        f = todo.pop(0)
        if type(f) is list:
            todo[:0] = f
        else:
            flat.append(f)
    FAULTS.extend(flat)
    TABLE.append((section, begin, None, flat))


def why(section, word, *begins):
    TABLE.extend((section, b, word, []) for b in begins)


# ---------------------------------------------------------------- E3-a
labels = lambda which, right: accepts("another text in the label " + which, "the labels are K0 and H0",
                                      when=lambda d: d["context"]["descriptors"][which] != right)
why("E3-a", "WORD", "Five places are easy", "One start document per file, as in mixed")
why("E3-a", "BOUND", "PROPOSED · Use descriptor.json", "The descriptor's members standing", "A later freeze is recorded")
why("E3-a", "SOURCE", "They are word for word those of S3 R3, except")
equal = lambda *kinds: lambda k, twin, e: next((twin[x] for x in kinds if twin[x]), None)
any_equal = names("an equal value lends its name to a new one", equal("alive", "dead", "catalogue"))
row("E3-a", "A formation makes a new value with the next number", any_equal,
    ev("interned in the Stage of a formation", lambda e: fragment(e, "Stage").update(interned=False), makes))
other_format = accepts("a start with a member format", "at /format", when=lambda d: "format" in d)
row("E3-a", "It has no member `format`", other_format)
at = lambda place: lambda w, d: None if w.endswith(" at " + place) else w
missing = lambda axis: lambda d: axis not in d.get("grant", {})
runs_without = lambda axis: Fault("runs a start whose only fault is that %s is missing" % axis, lambda p, r: [
    x["report"].update(cause="none") for x in p["pre-entry"] if x["report"]["cause"] == "missing-required-grant"
    and axis not in r.doc["grant"] and len(r.doc["grant"]) == 1])
row("E3-a", "Bind batch/start, one serial-root context",
    out("line", "batch"), out("line", "start"), accepts("another scope", "serial root scope"), accepts("another export", "export b only"),
    accepts("no or two handles", "at /offered", when=lambda d: not d["offered"]), accepts("two handles", "at /offered", when=lambda d: len(d["offered"]) > 1),
    accepts("a start without grant", "missing member grant"), accepts("a grant with other members", "at /grant/E"),
    accepts("a grant that is no number", "expected a natural at /grant"), accepts("an entry of two parameters", "at /program/definitions/d/parameters", "unary"),
    accepts("an entry by rules", "the entry must be a definition with a root"), runs_without("W"), runs_without("C"),
    put("line", "start_context", lambda x: {k: v for k, v in x["start_context"].items() if k != "admission_map"}, name="no admission map"),
    put("line", "start_context", lambda x: {k: v for k, v in x["start_context"].items() if k != "descriptors"}, name="no descriptors"),
    put("line", "start_context", lambda x: {k: v for k, v in x["start_context"].items() if k != "schedule"}, name="no schedule"))
both_labels = [labels("canonical", "K0"), labels("hash", "H0")]
row("E3-a", "The label `canonical` is K0 and the label `hash` is H0", both_labels)
row("E3-a", "Any other text there is a document error", both_labels)

# ---------------------------------------------------------------- E3-b
reuse_row = lambda row, title: names(title, lambda k, twin, e: (twin["alive"] or twin["dead"] or twin["catalogue"]) if row_of(e) == row else None)
operand = lambda e: fragment(e, "Quote")["contribution_reads"]
row("E3-b", "| case.form |", reprice("work is h(v)+1", is_row("case.form"), -1), reprice("construction is 1", is_row("case.form"), 0, -1),
    reprice("a natural payload counts as one", is_row("case.form"), lambda e: 1 - operand(e)[0]["contribution"]),
    out("case", "source", note=" (tag)"), in_stage("the tag is not resolved to its count", lambda f: f["header"].pop("count"), of("case")),
    in_stage("two slots", lambda f: f["slots"].append(f["slots"][0]), of("case")),
    reuse_row("case.form", "an equal case lends its name, nothing is staged"))
twice = lambda e: len({json.dumps(x["reference"]) for x in operand(e)}) < len(operand(e))
row("E3-b", "| tuple.form |", reprice("work is s+j", is_row("tuple.form"), -1), reprice("construction is j", is_row("tuple.form"), 0, -1),
    reprice("a natural field counts as one", is_row("tuple.form"), lambda e: len(operand(e)) - sum(x["contribution"] for x in operand(e))),
    reprice("a repeated field counts once", lambda e: e["event"] == "tuple" and quoted(e) and twice(e), -1),
    in_stage("the fields from the last to the first", lambda f: f["slots"].reverse(), of("tuple")),
    in_stage("a slot too few", lambda f: f["slots"].pop() if f["slots"] else None, of("tuple")),
    in_stage("without header", lambda f: f.pop("header"), of("tuple")),
    reprice("the empty tuple costs nothing", lambda e: e["event"] == "tuple" and quoted(e) and not operand(e), -1, -1),
    reuse_row("tuple.form", "an equal tuple lends its name, nothing is staged"))
why("E3-b", "FRAME", "Every formation has fresh backing.")

# ---------------------------------------------------------------- E3-c
why("E3-c", "SOURCE", "SOURCE · A06–08, with the entries")
why("E3-c", "WORD", "PROPOSED · Names of formed values.", "PROPOSED · What a name says.")
why("E3-c", "INSIDE", "An event that is refused, stopped before its quote")     # nothing is formed after it, so the counter never shows
why("E3-c", "OTHER", "In editions 1 and 2 equal contents have one name")
ZERO = ("canonical", "natural-zero")


def zero_inside(p, r):
    """a zero that is taken out of a compound of the pool keeps a name of its own"""
    for x in p["headlook"] + p["looked"] + p["look"]:
        if x.get("obtained_reference") == list(ZERO) and type(x["reference"]) is str:
            x["obtained_reference"] = "zero"


def pool_as_builtin(p, r):
    def walk(o):
        for k, v in o.items() if type(o) is dict else enumerate(o):
            if k in ("reference", "obtained_reference") and type(v) is str:
                o[k] = ["builtin", v]
            elif type(v) in (dict, list) and k != "start_context":
                walk(v)
    walk(p.lines)


row("E3-c", "Use pool labels except that any catalogue zero", Fault("a pool label is no name", pool_as_builtin),
    F("a catalogue zero has its label", lambda p: rename(p, lambda ref: "z" if ref == ZERO else None)), Fault("the zero inside a compound has another name", zero_inside))
row("E3-c", "The k-th value that a run forms", F("numbers from zero", lambda p: rename(p, lambda ref: ["formed", ref[1] - 1] if ref[0] == "formed" else None)),
    F("another word", lambda p: rename(p, lambda ref: ["made", ref[1]] if ref[0] == "formed" else None)))
row("E3-c", "A formation is a committed event of", [
    names("%s is no formation" % x, lambda k, twin, e, x=x: ["made", k] if row_of(e) == x else None) for x in FORMATIONS])
numbers = lambda title, new: F(title, lambda p: rename(p, lambda ref: ["formed", new(ref[1])] if ref[0] == "formed" else None))
row("E3-c", "It makes one value and takes the next number", numbers("the counter starts at 0", lambda k: k - 1), numbers("each formation takes two numbers", lambda k: 2 * k - 1))
same = lambda kind: lambda k, twin, e: {"zero": list(ZERO), "empty": ["builtin", "empty-tuple"], "none": ["builtin", "none"]}[kind] if twin["what"] == kind else None
only = lambda kind, *less: lambda k, twin, e: twin[kind] if not any(twin[x] for x in less) else None
alive, dead = names("an equal value that is alive lends its name", only("alive")), names("an equal value that has died lends its name", only("dead", "alive", "catalogue"))
row("E3-c", "It does so whatever the contents are", alive, dead,
    names("an equal value of the catalogue lends its name", only("catalogue", "alive", "dead")),
    names("a formed zero has the name of the catalogue's", same("zero")), names("a formed empty tuple has the name of the builtin one", same("empty")),
    names("a formed none has the name of the builtin one", same("none")))
wrong = lambda e: quoted(e) and row_of(e).endswith("wrong-kind")
row("E3-c", "Nothing else moves the counter", [moved("%s moves it too" % n, of(n, lambda e: paid(e) and row_of(e) not in FORMATIONS and not wrong(e)))
                                              for n in ("entry", "literal", "local", "call", "get")], moved("a wrong kind moves it too", wrong))


def fresh(title, when):
    """the result of these events has a name of its own, there and in what refers to that Commit"""
    def run(p, r):
        new = {}
        for e in p["event"]:
            if paid(e) and when(e):
                new[e["committed_prefix_after"]] = ["handed", len(new) + 1]
                for f in stages(e):
                    if "reference" in f:
                        f["reference"] = new[e["committed_prefix_after"]]
                    for b in f.get("bindings", []):
                        b["reference"] = new[e["committed_prefix_after"]]
        for x in p["operand"] + p["completed"] + p["argument"] + p["ready"]:
            if "origin" not in x and x["paid_event"]["commit_ordinal"] in new:
                x["reference"] = new[x["paid_event"]["commit_ordinal"]]
    return Fault(title, run)


def fresh_call(p, r):
    calls = {e["committed_prefix_after"] for e in p["call"] if paid(e)}
    for x in p["operand"] + p["completed"] + p["argument"] + p["ready"]:
        if x.get("paid_event", {}).get("commit_ordinal") in calls:
            x["reference"] = ["handed", 1]


row("E3-c", "Entry, literal, local, call and get hand on a value", [fresh("%s gives a name of its own" % n, of(n, lambda e: not wrong(e))) for n in ("entry", "literal", "local")],
    Fault("call gives a name of its own", fresh_call), fresh("get inside gives a name of its own", is_row("get.inside")),
    [fresh("%s gives a name of its own" % n, is_row(n)) for n in ("add.wrong-kind", "sub.wrong-kind", "compare.wrong-kind", "length.wrong-kind", "get.wrong-kind")])
row("E3-c", "A stop after Commit leaves the number given", ev("no name at a stop after the Commit", lambda e: [f.pop("reference") for f in stages(e)],
                                                              lambda e: makes(e) and stopped(e, "commit")))


def last_first(p, r):
    n = sum(map(makes, p["event"]))
    rename(p, lambda ref: ["formed", n + 1 - ref[1]] if ref[0] == "formed" else None)


row("E3-c", "So the names of the formed values are", Fault("the names in the reverse order", last_first), numbers("a gap after the first", lambda k: k + (k > 1)))
row("E3-c", "Two names may stand for equal contents", any_equal)


def unequal(k, twin, e):
    return ["formed", 1] if k == 2 and not any(twin[x] for x in ("alive", "dead")) else None


row("E3-c", "Equal names prove equal contents", names("the second formation has the name of the first, with other contents", unequal))
formed = lambda ref: type(ref) is list and ref[0] == "formed"


def empty_by_name(line):
    look = line["selected"]["accesses"][-1]
    line.update(selection="unmatched", failure={"definition": line["target"], "argument_references": [x["reference"] for x in line["ready_arguments"]], "held": []})
    line["rejected"].append({"accesses": line["selected"]["accesses"], "discarded_bindings": line["selected"]["substitution"], "rule": line["selected"]["rule"],
                             "failing_position": look["parameter_position"], "failure": {"payload_depth": look["payload_depth"], "reason": "non-empty-payload"}})
    del line["selected"]


by_name = [
    each("rule-selection", "a formed empty tuple is not seen as empty", empty_by_name, lambda x: x["selection"] == "matched" and any(
        a["access"] == "empty-payload-header" and formed(a["reference"]) for a in x["selected"]["accesses"])),
    put("analysis-select", "selection", lambda x: {"kind": "Q-CaseNone", "reference": ["builtin", "none"]}, lambda x: x["choice"] == ["option", 2]
        and x["subject_header"].get("alternative") == 0 and formed(x["subject_reference"]) and x["subject_header"]["choice"] == "option", "a formed none chooses no branch")]


def zero_by_name(p, r):
    zeros = {k for k, t in enumerate(r.run.twins, 1) if t["what"] == "zero"} if p["event"] else ()
    for x in p["opheader"] + p["contribution"]:
        if formed(x["reference"]) and x["reference"][1] in zeros:
            x["contribution"] = 0


row("E3-c", "So a test for zero, for the empty tuple", by_name, Fault("the width of a formed zero is 0", zero_by_name))
unlike = lambda e: e["event"] == "compare" and paid(e) and row_of(e) == "compare.same-width" and fragment(e, "Stage")["header"]["alternative"] == 1 \
    and heads(e)[0]["reference"] != heads(e)[1]["reference"]
row("E3-c", "Equal values are values with equal contents", reprice("a field with the name of an earlier one costs nothing", lambda e: e["event"] == "tuple" and quoted(e) and twice(e), -1),
    by_name, in_stage("equal numbers with two names are not equal", lambda f: f["header"].update(alternative=0), unlike))


def at_dead(change):
    def run(p, r):
        if any("subject_reference" in x["source"] for x in p["local"]):
            for i in r.run.dead_subjects:
                change(p.lines[i]["source"])
    return run


row("E3-c", "Nothing is kept about a value that has died", dead, Fault("the header of a dead subject stands beside its name", at_dead(lambda s: s.update(subject_header={"kind": "case"}))))
row("E3-c", "Only its number may still stand in a line", Fault("no subject_reference after the subject has died", at_dead(lambda s: s.pop("subject_reference"))),
    Fault("subject_reference null after the subject has died", at_dead(lambda s: s.update(subject_reference=None))))


def renamed(o):
    o["subject_reference"] = o.pop("argument_reference")


row("E3-c", "For a variable of a rule the member is `argument_reference`", each("row", "it is called subject_reference", renamed),
    each("source", "it is called subject_reference in a read", renamed, lambda s: "argument_reference" in s))
row("E3-c", "It names the argument in which the value was found", put(("row", "source"), "argument_reference", lambda o: o["reference"], name="it names the value found"))


def by_commit(p):
    made = [e["committed_prefix_after"] for e in p["event"] if makes(e)]
    rename(p, lambda ref: ["formed", made[ref[1] - 1]] if ref[0] == "formed" else None)


row("E3-c", "This edition names a formed value by its place", F("it is named by its Commit", by_commit), Fault("the names in the reverse order", last_first))


def last_producer(when, new):
    """a call as a child: the witness of the call's body instead of the call's own Commit"""
    def run(p, r):
        if not p["call"]:
            return
        for x in p["operand"] + p["completed"] + p["argument"] + p["ready"]:
            c = x.get("paid_event") and r.run.calls.get(x["paid_event"]["commit_ordinal"])
            if c and "origin" not in x and when(c, x["paid_event"]["commit_ordinal"], r.run):
                new(x, c)
    return run


body = lambda x, c: x.update(paid_event=c["paid"])
bare = lambda c, k, run: "origin" in c
swap = lambda x, c: (x.pop("paid_event"), x.update(origin=c["origin"]))
row("E3-c", "A nested call supplies its caller-site Commit", Fault("the last payment of the body", last_producer(lambda c, k, run: "paid" in c, body)),
    Fault("the last payment after a jump", last_producer(lambda c, k, run: "paid" in c and k in run.jumped, body)),
    Fault("the origin of a bare none at the end of the body", last_producer(bare, swap)))
row("E3-c", "Every record then names that Commit and no origin", Fault("the origin beside the Commit", last_producer(bare, lambda x, c: x.update(origin=c["origin"]))),
    Fault("the origin and no Commit", last_producer(bare, swap)))
row("E3-c", "This holds in place of the sentence of contract 68", Fault("the origin that the body gave", last_producer(bare, swap)))

# ---------------------------------------------------------------- E3-d
BUILTIN = {"option", "order", "truth"}


def declared(d):
    x = d.get("declarations")
    return [e[0] for e in x] if type(x) is list else list(x or ())


def fewer(less):
    """the number of grounds, less by less(document)"""
    def change(w, d):
        head, mark, rest = w.partition(" pre-entry faults")
        if not mark or not less(d):
            return w
        start, n = head.rsplit(" ", 1)
        return "%s %d%s%s" % (start, int(n) - less(d), mark, rest)
    return change


both = lambda d: sum(x in BUILTIN and x in declared(d)[:i] for i, x in enumerate(declared(d)))
row("E3-d", "A declaration that does both gives two grounds", refuses("a declaration that does both gives one ground", fewer(both)))


def repeated_out_of_range(d):
    count, n = {"option": 2, "order": 3, "truth": 2, **{e[0]: e[1] for e in d.get("declarations", []) if type(e) is list}}, 0
    for f in d["program"]["definitions"].values():
        for s in f["sites"].values():
            if s[0] == "case_of" and s[2] in count:
                arms = [a[0] for a in s[3]]
                n += sum(a >= count[s[2]] and a in arms[:i] for i, a in enumerate(arms))
    return n


row("E3-d", "A repeated number is checked against the count again", refuses("only its first place is checked", fewer(repeated_out_of_range)))

# ---------------------------------------------------------------- E3-e
row("E3-e", "For every event of these two names emit `FullHold`", each("fragment FullHold", "Hold in place of FullHold", lambda f: f.update(phase="Hold")),
    add("fragment FullHold", "replaces", [0, 0], name="replaces where there was no WorkHold"),
    out("fragment PairCheck", "construction_affordable", lambda f: not f["work_affordable"], " when work fails"),
    add(("opheader", "contribution"), "builtin_none", False))
interned = lambda n, part: [ev("interned %s in %s" % (n, part), lambda e: (fragment(e, "Stage") if part == "Stage" else fragment(e, "Commit")["publication"]).update(interned=n), makes)]
row("E3-e", "PROPOSED · No line of this edition has a member `interned`", interned(False, "Stage"), interned(False, "the publication"), interned(True, "Stage"))
row("E3-e", "A Stage fragment and the publication of a formation", [
    ev("%s in %s of %s" % (how, part, r), lambda e, part=part, change=change: change(fragment(e, "Stage") if part == "Stage" else fragment(e, "Commit")["publication"]),
       lambda e, r=r: makes(e) and row_of(e) == r)
    for r in FORMATIONS for part in ("Stage", "the publication") for how, change in (("no name", lambda f: f.pop("reference")), ("null", lambda f: f.update(reference=None)))])
COMPARES = ("compare.same-width", "compare.different-width")
slot_rows = {"tuple": ("tuple.form",), "case": ("case.form",), "compare": COMPARES}
contents = lambda f: f.update(slots=[{"kind": "value"} for _ in f["slots"]])
row("E3-e", "For a tuple or a case, also the order case of a Compare", [in_stage("no slots in " + n, lambda f: f.pop("slots"), is_row(*r)) for n, r in slot_rows.items()],
    [in_stage("contents, not names, in " + n, contents, lambda e, r=r: row_of(e) in r and fragment(e, "Stage")["slots"]) for n, r in slot_rows.items()])
row("E3-e", "For a natural they have no `slots`", [in_stage("slots in " + n, lambda f: f.update(slots=[]), is_row(n)) for n in ("add.natural", "sub.natural", "length.tuple")])


def tell(p, r):
    k = 0
    for e in p["event"]:
        if makes(e):
            k += 1
            if any(r.run.twins[k - 1][x] for x in ("alive", "dead", "catalogue")):
                for f in stages(e):
                    f["equal_before"] = True


row("E3-e", "They do not say whether an equal value was there before", Fault("they say it", tell))
row("E3-e", "An entry of accesses is one look at a value", members("headlook", "access phase parameter_position payload_depth reference"),
    out("headlook", "header"), out("headlook", "obtained_reference"), put("headlook", "parameter_position", lambda o: o["parameter_position"] - 1, name="positions from zero"),
    put("headlook", "payload_depth", lambda o: o["payload_depth"] + 1, name="depth from one"),
    put("headlook", "reference", lambda o: o["obtained_reference"], lambda o: "obtained_reference" in o, "reference names what was obtained"))
why("E3-e", "WORD", "E3-h gives the members of the objects")
why("E3-f", "FILES", "ZeroSeed and ZeroNew form", "Apart from the names of the start, its program and its map")
why("E3-g", "FRAME", "Its size, 64 there, belongs")

# ---------------------------------------------------------------- E3-h, before the first table
why("E3-h", "WORD", "PROPOSED · This section names the members", "PROPOSED · Objects that stand", "| Object | Members |", "| Member | Value |",
    "PROPOSED · source by event.", "| Event | Members of source |", "PROPOSED · Fragments.", "| Fragment | Further members |", "| Stage | see below |",
    "| Price of | Member of Quote |", "PROPOSED · Members of Stage beside phase.", "| Event | Members |", "| Paid event | route |", "SOURCE · Example.", "~~~json", "~~~",
    "The rules above hold if a line")
why("E3-h", "SOURCE", "Where a cited line of REF", "They come from a run of the reference")


def drop_all(title, bad):
    """members with such a value are left out, at every depth"""
    def walk(o):
        if type(o) is dict:
            for k in [k for k, v in o.items() if bad(v)]:
                del o[k]
            for k, v in o.items():
                if k != "start_context":
                    walk(v)
        elif type(o) is list:
            for v in o:
                walk(v)
    return F(title, lambda p: walk(p.lines))


row("E3-h", "A member named here is always there", drop_all("empty lists are left out", lambda v: v == []), drop_all("null is left out", lambda v: v is None),
    drop_all("false is left out", lambda v: v is False), drop_all("zero is left out", lambda v: type(v) is int and v == 0))
row("E3-h", "No object has a member that neither", [add(x, "note", "") for x in
    "event structure public-projection paid site origin operand argument completed ready header contribution digit result fragment opheader price evidence symbolic primitive "
    "source callframe primframe consframe row rejected selected parameter binding selection witness publication payload look projection stop headlook looked".split()],
    put("line", "start_context", lambda x: dict(x["start_context"], note=""), name="note in start_context"))


def in_rows_order(p, r):
    first = ["batch", "start", "observer", "kind", "start_context", "definition", "occurrence", "site", "visit", "activation", "event"]
    return "".join(json.dumps({k: x[k] for k in [k for k in first if k in x] + sorted(set(x) - set(first))}, ensure_ascii=False, separators=(",", ":")) + "\n" for x in p.lines)


row("E3-h", "The order of members in the file", Fault("the members in the order of the rows", in_rows_order))
row("E3-h", "A reference is the name of a value", F("a formed value is called by its number alone", lambda p: rename(p, lambda ref: ref[1] if ref[0] == "formed" else None)),
    F("a value of the edition is called by its second word", lambda p: rename(p, lambda ref: ref[1] if ref[0] != "formed" else None)))


def quote_numbers(keys):
    def walk(o):
        for k, v in o.items() if type(o) is dict else enumerate(o):
            if type(v) is int and (keys is None or k in keys):
                o[k] = str(v)
            elif type(v) in (dict, list) and k not in ("start_context", "projection"):
                walk(v)
    return lambda p: walk(p.lines)


row("E3-h", "Numbers, digits included, are JSON numbers", F("numbers in quotes", quote_numbers(None)), F("digits in quotes", quote_numbers({"digit"})),
    F("naturals in quotes", quote_numbers({"natural", "value"})), put("projection", "result", lambda o: str(o["result"]), name="a natural result in quotes"))


def of_grant(e):
    f = [max(0, a - b) for a, b in zip([e["requested"][0], e["requested"][1] or 0], e["initial"])]
    e["deficits"] = f


row("E3-h", "A width w, a construction c, and W and C", ev("the deficits against the grant", of_grant, refused),
    each("event", "C of the evidence is that of the grant", lambda e: fragment(e, "WorkCheck")["width_evidence"]["symbolic_deficit"].update(C=e["initial"][1]),
         lambda e: "width_evidence" in (fragment(e, "WorkCheck") or {})))
SITE = "definition occurrence site"
row("E3-h", "| site object |", members("site", SITE), [put(p, k, lambda o, k=k: o[k]["site"], lambda o, k=k: k in o and type(o[k]) is dict, k + " is a string")
    for k, p in (("let_site", ("source", "structure")), ("subject_site", "structure"), ("analysis_site", ("source", "binding")), ("body", ("selection", "selected")))])


def callee_pays(p, r):
    new = {e["committed_prefix_after"]: fragment(e, "Stage")["activation"] for e in p["call"] if paid(e)}
    for x in p["paid"]:
        x["activation"] = new.get(x["commit_ordinal"], x["activation"])


row("E3-h", "| paid event |", members("paid", SITE + " visit activation commit_ordinal"), put("paid", "commit_ordinal", lambda o: o["commit_ordinal"] - 1, name="Commits from zero"),
    Fault("a call's Commit has the callee's activation", callee_pays))


def subject_place(p, r):
    at = {(x["site"], x["visit"]): x["subject_site"] for x in p["analysis-enter"]}
    for x in p["origin"]:
        x.update(at[x["site"], x["visit"]])


row("E3-h", "| origin |", members("origin", SITE + " visit activation origin"), Fault("the place of the subject, not of the analysis", subject_place))
is_bare = lambda o: "origin" in o
row("E3-h", "| completed operand |", [members(x, "position reference paid_event site", note=" in " + n) for x, n in (("operand", "source"), ("completed", "a frame"))],
    [out(x, "origin", note=" in " + n) for x, n in (("operand", "source"), ("completed", "a frame"))],
    put(("operand", "completed"), "position", lambda o: o["position"] - 1, name="positions from zero"),
    add(("operand", "completed"), "paid_event", None, is_bare, "paid_event beside the origin of a bare none"))
row("E3-h", "| completed argument |", members("argument", "position reference paid_event"), out("argument", "origin"), add("argument", "site", lambda o: "x"),
    add("argument", "paid_event", None, is_bare, "paid_event beside the origin of a bare none"))


def nested_bare(p, r):
    deep = {(x["site"], x["visit"]) for x in p["analysis-select"] if "origin" in x["subject_origin"]}
    for x in p["ready"]:
        if "origin" in x and (x["origin"]["site"], x["origin"]["visit"]) in deep:
            x["paid_event"] = None


row("E3-h", "| ready argument |", members("ready", "position reference paid_event"), out("ready", "origin"), out("ready", "paid_event", is_bare, " for a bare none"),
    Fault("no payment for a bare none whose subject is one", nested_bare))
is_kind = lambda k: lambda o: o["kind"] == k
row("E3-h", "| header |", members("header", "kind", is_kind("natural"), " (natural)"), members("header", "kind arity", is_kind("tuple"), " (tuple)"),
    members("header", "kind choice count alternative", is_kind("case"), " (case)"), add("header", "width", 1, is_kind("natural"), "width of a natural"),
    put("header", "choice", lambda o: [o["choice"], o["count"]], name="the choice with its count"))
row("E3-h", "| contribution read |", members("contribution", "access phase position reference contribution"), put("contribution", "position", lambda o: o["position"] - 1, name="positions from zero"),
    put("contribution", "contribution", lambda o: 1, name="each value counts as one"))
sizing = lambda o: "sweep" not in o
row("E3-h", "| digit read |", members("digit", "position index digit reference", sizing, " (sizing)"), members("digit", "position index digit reference sweep", lambda o: "sweep" in o, " (Compare)"),
    add("digit", "sweep", "size", sizing, "sweep in Add and Sub"), put("digit", "position", lambda o: o["position"] - 1, name="positions from zero"),
    put("digit", "index", lambda o: o["index"] + 1, name="the lowest index is one"))
row("E3-h", "| result source |", members("result", "kind reference"))
row("E3-h", "PROPOSED · The members of a private-event line are", members("event", "batch start observer kind start_context definition occurrence site"))

# ---------------------------------------------------------------- E3-h, the members of an event
E = lambda name, value, when=None: ev(name, lambda e: e.update(value(e)), when)
row("E3-h", "| visit |", members("event", "visit"), E("always 1", lambda e: {"visit": 1}))
new_act = lambda e: {"activation": fragment(e, "Stage")["activation"]}
row("E3-h", "| activation |", members("event", "activation"), E("a call has the callee's", new_act, of("call", paid)))
EVENTS = "entry literal local call tuple case add sub compare get length".split()
row("E3-h", "| event |", [put("event", "event", lambda e: other(e["event"]), of(n), "another word for " + n) for n in EVENTS], out("event", "event"))
empty_source = {"source": {}}
row("E3-h", "| source |", out("event", "source"), E("empty for a refused event", lambda e: empty_source, refused),
    [E("empty at a stop after " + a if a != "before-quote" else "empty at a stop before the quote", lambda e: empty_source, lambda e, a=a: stopped(e, a)) for a in ("before-quote", "hold", "commit")],
    ev("without operands for a refused event", lambda e: e["source"].pop("operands", None), refused))
row("E3-h", "| initial |", members("event", "initial"), E("what is left", lambda e: {"initial": e["balances_before"]}), E("the grant object", lambda e: {"initial": dict(zip("WC", e["initial"]))}))
row("E3-h", "| balances_before |", members("event", "balances_before"), E("what is left afterwards", lambda e: {"balances_before": e["settled"]}))
signed = lambda e: {"deficits": [e["requested"][0] - e["balances_before"][0], e["requested"][1] - e["balances_before"][1]]}
quote_stop = lambda e: stopped(e, "before-quote")
row("E3-h", "| requested, deficits |", members("event", "requested deficits"), E("no request when refused", lambda e: {"requested": None}, refused),
    E("differences with their sign", signed, lambda e: refused(e) and e["requested"][1] is not None),
    E("no deficits for a paid event", lambda e: {"deficits": None}, paid), E("no deficits at a stop under the hold", lambda e: {"deficits": None}, lambda e: stopped(e, "hold")),
    E("[0,0] requested at a stop before the quote", lambda e: {"requested": [0, 0]}, quote_stop), E("[0,0] as deficits at a stop before the quote", lambda e: {"deficits": [0, 0]}, quote_stop))
minus = lambda a, b: [a[0] - b[0], a[1] - b[1]]
row("E3-h", "| settled |", members("event", "settled"), E("before the event", lambda e: {"settled": e["balances_before"]}, paid),
    E("before the release at a stop under the hold", lambda e: {"settled": minus(e["settled"], e["requested"])}, lambda e: stopped(e, "hold")),
    E("before the release at a refusal for a measured size", lambda e: {"settled": minus(e["settled"], [e["requested"][0], 0])}, lambda e: e["phase"] == "ConstructionCheck"))
unpaid = lambda e: not paid(e)
row("E3-h", "| attempted_debit |", members("event", "attempted_debit"), E("the request of a refused event", lambda e: {"attempted_debit": e["requested"]}, refused),
    E("the request at a stop under the hold", lambda e: {"attempted_debit": e["requested"]}, lambda e: stopped(e, "hold")),
    E("[0,0] without a payment", lambda e: {"attempted_debit": [0, 0]}, unpaid))
row("E3-h", "| debit_attempted |", out("event", "debit_attempted"), E("false for a paid event", lambda e: {"debit_attempted": False}, paid),
    E("true for a refused event", lambda e: {"debit_attempted": True}, refused), E("true at a stop", lambda e: {"debit_attempted": True}, lambda e: unpaid(e) and not refused(e)))
row("E3-h", "| event_debit |", members("event", "event_debit"), E("null without a payment", lambda e: {"event_debit": None}, unpaid))


def debit_before(p, r):
    last = [0, 0]
    for e in p["event"]:
        now, e["latest_debit"] = e["latest_debit"], last
        last = now


row("E3-h", "| latest_debit |", out("event", "latest_debit"), Fault("without this event", debit_before), E("[0,0] for an event that isn't paid", lambda e: {"latest_debit": [0, 0]}, unpaid),
    E("null when nothing was paid", lambda e: {"latest_debit": None}, lambda e: not e["committed_prefix_after"]))
row("E3-h", "| committed_prefix_before, committed_prefix_after |", members("event", "committed_prefix_before committed_prefix_after"),
    E("after as before", lambda e: {"committed_prefix_after": e["committed_prefix_before"]}), E("before as after", lambda e: {"committed_prefix_before": e["committed_prefix_after"]}))
row("E3-h", "| committed_pair |", members("event", "committed_pair"), E("without this event", lambda e: {"committed_pair": minus(e["committed_pair"], e["event_debit"])}),
    E("the last debit alone", lambda e: {"committed_pair": e["latest_debit"]}))
row("E3-h", "| fragments |", out("event", "fragments"), E("the last first", lambda e: {"fragments": e["fragments"][::-1]}))
request = lambda e: {"holds_reached": [e["requested"]]}
row("E3-h", "| holds_reached |", out("event", "holds_reached"), E("null at a stop before the quote", lambda e: {"holds_reached": None}, quote_stop),
    [E("the request after a refused " + c, request, lambda e, c=c: refused(e) and e["phase"] == c) for c in ("PairCheck", "WorkCheck")],
    E("not the pair", lambda e: {"holds_reached": []}, lambda e: fragment(e, "FullHold") and not sized(e)),
    E("Add and Sub without [w,0]", lambda e: {"holds_reached": e["holds_reached"][1:]}, sized), E("the last first", lambda e: {"holds_reached": e["holds_reached"][::-1]}),
    E("[w,c] also if the size does not fit", lambda e: {"holds_reached": e["holds_reached"] + [e["requested"]]}, lambda e: e["phase"] == "ConstructionCheck"))
row("E3-h", "| holds_released |", out("event", "holds_released"), E("[] in spite of a Release", lambda e: {"holds_released": []}), E("the hold of a paid event", lambda e: {"holds_released": e["holds_reached"][-1:]}, paid),
    E("both holds of Add and Sub", lambda e: {"holds_released": e["holds_reached"]}, lambda e: stopped(e, "hold")))
row("E3-h", "| holds_consumed |", out("event", "holds_consumed"), E("[] for a paid event", lambda e: {"holds_consumed": []}), E("the hold that was given back", lambda e: {"holds_consumed": e["holds_reached"][-1:]}, unpaid))
row("E3-h", "| outstanding |", members("event", "outstanding"), E("the hold at a stop under it", lambda e: {"outstanding": e["requested"]}, lambda e: stopped(e, "hold")))
row("E3-h", "| held_account, request_prefix, trail_prefix |", members("event", "held_account request_prefix trail_prefix"))
none_left = lambda k: lambda e: e.get(k) == []
row("E3-h", "| pending_arguments |", out("event", "pending_arguments"), out("event", "pending_arguments", none_left("pending_arguments"), " when there is none"),
    E("[] although there are some", lambda e: {"pending_arguments": []}))


def without_frames(k, event):
    return E("no frame of " + event, lambda e: {k: [f for f in e[k] if f["event"] != event]}, lambda e: k in e)


row("E3-h", "| pending_primitives |", [without_frames("pending_primitives", n) for n in ("add", "sub", "compare", "get", "length")],
    add("event", "pending_primitives", [], name="[] when there is none"), out("event", "pending_primitives", lambda e: quote_stop(e) and not e["pending_primitives"], " at a stop before the quote when there is none"))
row("E3-h", "| pending_construction |", [without_frames("pending_construction", n) for n in ("tuple", "case")],
    add("event", "pending_construction", [], lambda e: not quote_stop(e), "[] when there is none"), add("event", "pending_construction", [], quote_stop, "[] at a stop before the quote when there is none"))
row("E3-h", "| pending_loops |", members("event", "pending_loops"), add("event", "pending_loops", [], name="in every event"))
row("E3-h", "| primitive |", [out("event", "primitive", of(n), " in " + n) for n in ("add", "sub", "compare")], [out("event", "primitive", of(n, refused), " in a refused " + n) for n in ("add", "sub", "compare")],
    [add("event", "primitive", {}, of(n), "in " + n) for n in ("get", "length", "tuple")], add("event", "primitive", {}, of("add sub compare", quote_stop), "at a stop before the quote"))
row("E3-h", "| phase |", members("event", "phase"), E("HostStop at a stop after the Commit", lambda e: {"phase": "HostStop"}, lambda e: stopped(e, "commit")),
    [E("Refused, not " + c, lambda e: {"phase": "Refused"}, lambda e, c=c: refused(e) and e["phase"] == c) for c in ("WorkCheck", "PairCheck", "ConstructionCheck")],
    [E("another phase at a stop " + a, lambda e: {"phase": "FullHold"}, lambda e, a=a: stopped(e, a)) for a in ("before-quote", "hold")])
ending = lambda k, when, title: ev(title, lambda e: e["terminal"].pop(k, None), when)
row("E3-h", "| terminal |", out("event", "terminal"), ending("commit", lambda e: "stop" not in e["terminal"], "no commit for a paid event"), ending("commit", lambda e: stopped(e, "commit"), "only the stop after a stop at the Commit"),
    ending("stop", lambda e: stopped(e, "commit"), "only the commit after a stop at the Commit"), ending("stop", refused, "no stop for a refused event"),
    ending("stop", lambda e: stopped(e, "before-quote"), "no stop before the quote"), ending("stop", lambda e: stopped(e, "hold"), "no stop under the hold"),
    ev("the commit of another event", lambda e: e["terminal"]["commit"].update(commit_ordinal=1), lambda e: "commit" in e["terminal"]))
context = lambda title, change: put("line", "start_context", lambda x: change(dict(x["start_context"])), name=title)


def less_context(k):
    return context(k + " left out", lambda c: {n: v for n, v in c.items() if n != k})


OWN = "offered selection choices entry grant admitted_input canonical_zero meaning_manifest".split()
row("E3-h", "PROPOSED · start_context is one flat object", [less_context(k) for k in "admission admission_map build descriptors export program schedule scope".split() + OWN],
    context("the context as one member", lambda c: {"context": {k: v for k, v in c.items() if k not in OWN}, **{k: v for k, v in c.items() if k in OWN}}))
cut_stop = lambda o: "axis" in o and "phase" in o
axis = lambda a: put("stop", "axis", lambda o: "pair", lambda o: cut_stop(o) and o["axis"] == a, "another word for " + a)
row("E3-h", "PROPOSED · The stop object of a refused event", members("stop", SITE + " visit axis phase limiting_scope", cut_stop), axis("work"), axis("construction"),
    [put("stop", "phase", lambda o: "Refused", lambda o, c=c: cut_stop(o) and o["phase"] == c, "not the name of " + c) for c in ("WorkCheck", "PairCheck", "ConstructionCheck")])

# ---------------------------------------------------------------- E3-h, frames
LISTS = ("pending_arguments", "pending_primitives", "pending_construction")


def frames(title, change):
    """change(event, list) gives the new list"""
    def run(e):
        for k in LISTS:
            if k in e:
                e[k] = change(e, e[k])
    return ev(title, run)


own = lambda e, fs: [f for f in fs if f["activation"] == e["activation"]]
row("E3-h", "PROPOSED · A frame is open while a child", frames("no frames", lambda e, fs: []), frames("only the frames of this activation while a call runs", own))


def itself(e):
    k = {"tuple": "pending_construction", "case": "pending_construction", "call": "pending_arguments"}.get(e["event"], "pending_primitives")
    n = len(e["source"]["operands"]) if "operands" in e["source"] else 1
    e[k] = e.get(k, []) + [{"definition": e["definition"], "occurrence": e["occurrence"], "site": e["site"], "activation": e["activation"], "position": n, "completed": []}]


row("E3-h", "It is closed when the last child has returned", [ev("%s lists itself" % n, itself, of(n)) for n in "call tuple case add sub compare get length".split()])
row("E3-h", "Each list goes from the outermost frame", [E("the innermost first in " + k, lambda e, k=k: {k: e[k][::-1]}, lambda e, k=k: k in e) for k in LISTS],
    [E("without those of the callers in " + k, lambda e, k=k: {k: own(e, e[k])}, lambda e, k=k: k in e) for k in LISTS])
FRAMES = ("callframe", "primframe", "consframe")
row("E3-h", "A frame has the three members of a site object", [members(x, SITE + " activation position child completed", note=" in " + n) for x, n in zip(FRAMES, ("a call", "a primitive", "a formation"))],
    put(FRAMES, "position", lambda o: o["position"] - 1, name="positions from zero"), put(FRAMES, "completed", lambda o: [], name="no child has returned"))
row("E3-h", "The frame of a call has also target", members("callframe", "target"), each("callframe", "completed operands", lambda f: [x.update(site={}) for x in f["completed"]]),
    add("callframe", "event", "call"))
row("E3-h", "The other frames have also event", [members(x, "event", note=" in " + n) for x, n in zip(FRAMES[1:], ("a primitive", "a formation"))],
    [each(x, "completed arguments in " + n, lambda f: [c.pop("site") for c in f["completed"]]) for x, n in zip(FRAMES[1:], ("a primitive", "a formation"))])
row("E3-h", "The frames of tuples and cases have also contribution_reads", [out("consframe", "contribution_reads", lambda f, n=n: f["event"] == n, " in " + n) for n in ("tuple", "case")],
    put("consframe", "contribution_reads", lambda f: f["contribution_reads"][:-1], name="not for the last child"), add("primframe", "contribution_reads", []), add("callframe", "contribution_reads", []))


def children(s):
    """the child sites of a written site"""
    if s[0] == "case_of":
        return [s[1]] + [arm[1] for arm in s[3]] + [s[4]] * (s[4] is not None)
    return {"let": s[1:3], "get": s[1:3], "length": s[1:2], "case": s[3:4], "local": [], "literal": []}.get(s[0]) if s[0] not in ("call", "tuple", "prim") else s[-1]


def unpriced_frame(form, child):
    """a frame while a child of a let or an analysis is evaluated"""
    def run(p, r):
        inside = {}
        for d, f in r.doc["program"]["definitions"].items() if p["event"] else ():
            for o, s in f["sites"].items():
                todo = [s[child]] if s[0] == form else []
                while todo:
                    x = todo.pop()
                    inside[d + "." + x] = d + "." + o
                    todo += children(f["sites"][x])
        for e in p["event"]:
            if e["site"] in inside:
                e["pending_construction"] = [{"site": inside[e["site"]], "event": form}] + e.get("pending_construction", [])
    return Fault("a frame of " + form, run)


row("E3-h", "A let and an analysis have no frame", unpriced_frame("let", 1), unpriced_frame("case_of", 1))

# ---------------------------------------------------------------- E3-h, source
src = lambda names, when, note="": members("source", names, when, note)
of_event = lambda n, names: [ev("%s %s" % (m, how), lambda e, m=m, change=change: change(e["source"], m), of(n)) for m in names.split()
                             for how, change in (("left out", lambda s, m: s.pop(m, None)), ("with another value", lambda s, m: s.update({m: other(s[m])}) if m in s else None))]
row("E3-h", "| entry | binder", of_event("entry", "binder handle reference"))


def label_name(p, r):
    for e in p["literal"]:
        e["source"]["literal"] = e["source"]["reference"]


row("E3-h", "| literal | literal", of_event("literal", "literal reference"), Fault("the name, not the label as written", label_name))
row("E3-h", "| local of a parameter |", src("binder bound_by_commit reference", lambda s: "bound_by_commit" in s))
row("E3-h", "| local of a let |", src("binder let_site activation bound_at_prefix reference initializer_paid_event", lambda s: "let_site" in s), out("source", "initializer_origin"),
    add("source", "initializer_paid_event", None, lambda s: "initializer_origin" in s, "a payment beside the origin"))
BINDING = "binder reference activation analysis_site analysis_visit branch_position bound_at_prefix subject_reference subject_origin"
row("E3-h", "| local of a branch |", src(BINDING, lambda s: "analysis_site" in s))
ROW = "binder reference rule parameter_position payload_depth activation bound_at_prefix argument_reference argument_paid_event"
row("E3-h", "| local of a rule variable |", src(ROW, lambda s: "argument_reference" in s), out("source", "argument_origin"))
row("E3-h", "| call | target", of_event("call", "target child_sites formals"), ev("the parameters without their definition", lambda e: e["source"].update(
    formals=[x.split(".", 1)[1] for x in e["source"]["formals"]]), of("call")))
row("E3-h", "| case | operands", of_event("case", "operands choice count alternative"))
row("E3-h", "| tuple, Add, Sub, Compare, get, length | operands", [ev("no operands in " + n, lambda e: e["source"].pop("operands"), of(n)) for n in "tuple add sub compare get length".split()],
    [ev("position in " + n, lambda e: e["source"].update(arity=1), of(n)) for n in "tuple add sub compare get length".split()])
row("E3-h", "operands are completed operands in written order", ev("the last operand first", lambda e: e["source"]["operands"].reverse(), lambda e: "operands" in e["source"]))
tail = lambda o: o.update(binder=o["binder"].split(".", 1)[1])
row("E3-h", "A binder is written as in E3-a", each("source", "a parameter without its definition", tail, lambda s: "binder" in s and "bound_by_commit" in s),
    each(("source", "let-extension"), "a let without its definition", tail, lambda s: "let_site" in s),
    each(("source", "binding"), "a branch by its number, not its place", lambda s: s.update(binder=s["binder"].rsplit(".b", 1)[0]), lambda s: "analysis_site" in s),
    each(("source", "row"), "a rule variable without its rule", lambda s: s.update(binder=".".join(s["binder"].split(".r%d." % s["rule"]))), lambda s: "argument_reference" in s),
    each("parameter", "a parameter without its definition in bindings", tail))

# ---------------------------------------------------------------- E3-h, fragments
row("E3-h", "Each has phase, which is its name", members("fragment", "phase"))
is_check = lambda f: f["phase"] in ("WorkCheck", "PairCheck")
row("E3-h", "A paid event has Quote, one check, FullHold, Stage and Commit", [cut_fragment(x, paid) for x in ("Quote", "PairCheck", "WorkCheck", "FullHold", "Stage", "Commit")],
    E("two checks", lambda e: {"fragments": [g for f in e["fragments"] for g in ([f, f] if is_check(f) else [f])]}, paid))


def after(phase, last):
    """the fragment stands after another one"""
    def change(e):
        f = fragment(e, phase)
        rest = [x for x in e["fragments"] if x is not f]
        i = next(i for i, x in enumerate(rest) if x["phase"] == last)
        e["fragments"] = rest[:i + 1] + [f] + rest[i + 1:]
    return change


has = lambda *phases: lambda e: all(fragment(e, x) for x in phases)
row("E3-h", "Add and Sub on two naturals have WorkHold and SizePass", [cut_fragment(x, of(n, paid)) for n in ("add", "sub") for x in ("WorkHold", "SizePass")],
    ev("SizePass before WorkHold", after("WorkHold", "SizePass"), has("WorkHold", "SizePass")), ev("SizePass after FullHold", after("SizePass", "FullHold"), has("SizePass", "FullHold")))
row("E3-h", "A get of a tuple by a natural has PositionCheck", [cut_fragment("PositionCheck", is_row(x)) for x in ("get.inside", "get.outside")],
    ev("after Stage", after("PositionCheck", "Stage"), has("PositionCheck", "Stage")),
    ev("also for a wrong kind", lambda e: e["fragments"].insert(3, {"phase": "PositionCheck", "accesses": []}), is_row("get.wrong-kind")))
longer = lambda f: lambda e: {"fragments": e["fragments"] + [dict(f, pair=e["requested"])]}
row("E3-h", "An event refused by its first check ends", [E("a Release after a refused " + c, longer({"phase": "Release"}), lambda e, c=c: refused(e) and e["phase"] == c) for c in ("WorkCheck", "PairCheck")],
    [cut_fragment(c, lambda e, c=c: refused(e) and e["phase"] == c) for c in ("WorkCheck", "PairCheck")])
sized_refusal = lambda e: e["phase"] == "ConstructionCheck"
row("E3-h", "A refusal for a measured size ends", [cut_fragment(x, sized_refusal) for x in ("SizePass", "ConstructionCheck", "Release")], ev("Release before the check", after("ConstructionCheck", "Release"), sized_refusal))
row("E3-h", "A stop under the hold ends", [cut_fragment(x, lambda e: stopped(e, "hold")) for x in ("FullHold", "HostStop", "Release")],
    ev("Release before HostStop", after("HostStop", "Release"), lambda e: stopped(e, "hold")))
q = lambda n, names: [ev("%s %s in %s" % (m, how, n), lambda e, m=m, change=change: change(fragment(e, "Quote"), m), of(n, quoted)) for m in names.split()
                      for how, change in (("left out", lambda s, m: s.pop(m, None)), ("with another value", lambda s, m: s.update({m: other(s[m])}) if m in s else None))]


def no_price(e):
    f = fragment(e, "Quote")
    for k in [k for k in f if k.endswith("_price")]:
        del f[k]


row("E3-h", "| Quote |", members("fragment Quote", "requested"), q("call", "prepayment"), q("tuple", "arity contribution_reads"), q("case", "arity contribution_reads"),
    [q(n, "operand_headers") for n in ("add", "sub", "compare", "get", "length")], [ev("no price in " + n, no_price, of(n, quoted)) for n in ("add", "sub", "compare")],
    [ev("a price in " + n, lambda e: fragment(e, "Quote").update(price={}), of(n, quoted)) for n in ("get", "length")])
PAIRED = ("tuple.form", "case.form", "length.tuple") + COMPARES


def other_check(e):
    f = next(x for x in e["fragments"] if is_check(x))
    if f["phase"] == "PairCheck":
        value = f["work_affordable"] and f["construction_affordable"]
        f.clear()
        f.update(phase="WorkCheck", affordable=value)
    else:
        value = f["affordable"]
        f.clear()
        f.update(phase="PairCheck", work_affordable=value, construction_affordable=True)


row("E3-h", "| PairCheck |", members("fragment PairCheck", "work_affordable construction_affordable"), [ev("WorkCheck in " + n, other_check, is_row(n)) for n in PAIRED])
WORKED = ("top.entry", "literal.read", "local.read", "call.ordinary", "add.natural", "sub.natural", "add.wrong-kind", "sub.wrong-kind", "compare.wrong-kind", "length.wrong-kind",
          "get.inside", "get.outside", "get.wrong-kind")
evidence = lambda n: lambda e: e["event"] == n and "width_evidence" in (fragment(e, "WorkCheck") or {})
in_check = lambda n, m: ev("%s left out in %s" % (m, n), lambda e: fragment(e, "WorkCheck").pop(m), evidence(n))
row("E3-h", "| WorkCheck |", members("fragment WorkCheck", "affordable"), [ev("PairCheck in " + n, other_check, is_row(n)) for n in WORKED],
    [in_check(n, m) for n in ("add", "sub") for m in ("size_pass", "width_evidence")], put("fragment WorkCheck", "size_pass", lambda f: "none", name="another word for unreached"),
    add("fragment WorkCheck", "size_pass", "unreached", lambda f: not f["affordable"], "size_pass in every refusal"), add("fragment WorkCheck", "size_pass", "reached", lambda f: f["affordable"], "size_pass in a passed check"))
row("E3-h", "| WorkHold |", members("fragment WorkHold", "pair unreserved"))


def swap_digits(f):
    f["digit_reads"].sort(key=lambda x: (x["index"], -x["position"]))


longer_of = lambda f: {x["position"] for x in f["digit_reads"] if x["index"] == max(y["index"] for y in f["digit_reads"])}
row("E3-h", "| SizePass |", members("fragment SizePass", "construction digit_reads"), each("fragment SizePass", "the right digit first", swap_digits),
    put("fragment SizePass", "digit_reads", lambda f: f["digit_reads"][::-1], name="from the highest index down"),
    each("fragment SizePass", "a digit 0 where there is none", lambda f: f["digit_reads"].append(dict(f["digit_reads"][-1], position=3 - f["digit_reads"][-1]["position"], digit=0)), lambda f: len(longer_of(f)) == 1))
row("E3-h", "| ConstructionCheck |", members("fragment ConstructionCheck", "affordable deficit"),
    ev("also when the size fits", lambda e: e["fragments"].insert(4, {"phase": "ConstructionCheck", "affordable": True, "deficit": 0}), lambda e: sized(e) and fragment(e, "FullHold")))
row("E3-h", "| FullHold |", members("fragment FullHold", "pair unreserved replaces"))
wide = lambda f: f["arity"] and not f["accesses"]
row("E3-h", "| PositionCheck |", members("fragment PositionCheck", "arity tuple index in_range accesses"), [
    each("looked", "%s of the access %s" % (m, how), lambda x, m=m, change=change: change(x, m), lambda x: x["phase"] == "PositionCheck")
    for m in "access phase position reference value".split() for how, change in (("left out", lambda x, m: x.pop(m)), ("with another value", lambda x, m: x.update({m: other(x[m])})))],
    put("fragment PositionCheck", "accesses", lambda f: [{"access": "index-value"}], wide, "an access although bits(i)>bits(j)"),
    put("fragment PositionCheck", "accesses", lambda f: [{"access": "index-value"}], lambda f: not f["arity"], "an access although j=0"),
    put("fragment PositionCheck", "accesses", lambda f: [], lambda f: f["accesses"] and not f["in_range"], "no access for an index outside that is not wider"))


def lose(member):
    return each("fragment Commit", member + " missing in publication", lambda f: f["publication"].pop(member, None))


row("E3-h", "| Commit |", members("fragment Commit", "debit paid_event publication"), each("fragment Commit", "phase in publication", lambda f: f["publication"].update(phase="Stage")),
    [lose(m) for m in "activation definition bindings reference header slots natural width binary_digits accesses construction payload_source order_witness route result_source arity".split()])
row("E3-h", "| HostStop |", members("fragment HostStop", "after cause outstanding"))
row("E3-h", "| Release |", members("fragment Release", "pair"), ev("nothing given back after a refused size", lambda e: fragment(e, "Release").update(pair=[0, 0]), sized_refusal),
    ev("the first hold at a stop", lambda e: fragment(e, "Release").update(pair=e["holds_reached"][0]), lambda e: stopped(e, "hold")))
in_heads = lambda n, title, change, when=None: ev(title, lambda e: [change(h) for h in heads(e) if when is None or when(h)], of(n))
row("E3-h", "An operand header has access", members("opheader", "access phase position reference contribution kind"), members("opheader", "width", natural), put("opheader", "position", lambda o: o["position"] - 1, name="positions from zero"),
    [put("opheader", "kind", lambda o: "value", is_kind(k), "another word for " + k) for k in ("natural", "tuple", "case")], add("opheader", "width", 1, lambda o: not natural(o), "a width without a natural"),
    in_heads("length", "no arity in a length of a tuple", lambda h: h.pop("arity", None)), in_heads("length", "another arity in a length of a tuple", lambda h: h.update(arity=h["arity"] + 1), lambda h: "arity" in h),
    in_heads("get", "arity of the tuple in a get", lambda h: h.update(arity=1), is_kind("tuple")), in_heads("add sub compare", "arity of a tuple in Add, Sub and Compare", lambda h: h.update(arity=1), is_kind("tuple")))


def price(member, names, when, note):
    """the price object: the member itself, and each of its members"""
    def change(m, how):
        def run(e):
            o = fragment(e, "Quote").get(member)
            if m in o:
                if how:
                    del o[m]
                else:
                    o[m] = other(o[m])
        return run
    ok = lambda e: quoted(e) and member in fragment(e, "Quote") and when(e)

    def under(e):
        f = fragment(e, "Quote")
        f["price"] = f.pop(member)
    return [ev("the price is called price" + note, under, ok)] + [ev("%s %s%s" % (m, "left out" if how else "with another value", note), change(m, how), ok) for m in names.split() for how in (1, 0)]


always = lambda e: True
row("E3-h", "| Add, Sub on two naturals | natural_add_price", [price("natural_%s_price" % n, "left_width right_width m p T R work", always, " in " + n) for n in ("add", "sub")],
    ev("R of Sub is m+1", lambda e: fragment(e, "Quote")["natural_sub_price"].update(R=fragment(e, "Quote")["natural_sub_price"]["m"] + 1), of("sub", sized)))
gamma = lambda n, title: ev(title, lambda e: fragment(e, "Quote")["b8_price"].update(gamma=2), is_row(n))
row("E3-h", "| Compare on two naturals | b8_price", price("b8_price", "route a b m p alpha R T gamma", is_row(*COMPARES), ""), gamma(COMPARES[0], "another gamma for equal widths"), gamma(COMPARES[1], "another gamma for unequal widths"))
row("E3-h", "| a wrong kind | wrong_kind_add_price", [price(m, "route contributions alpha R T gamma", is_row(n + ".wrong-kind"), " in " + n)
    for n, m in (("add", "wrong_kind_add_price"), ("sub", "wrong_kind_sub_price"), ("compare", "b8_price"))])
row("E3-h", "width_evidence has classification", members("evidence", "classification minimum exact_width exact_deficit possible_widths deficit_image symbolic_deficit"),
    [put("evidence", "classification", lambda o: "unknown", lambda o, c=c: o["classification"] == c, "another word for " + c) for c in ("sufficient", "short", "undetermined")],
    [put("evidence", k, lambda o: "none", lambda o, k=k: o[k] is None, k + " not null when there are more") for k in ("exact_width", "exact_deficit")],
    [put("evidence", k, lambda o: None, lambda o, k=k: o[k] is not None, k + " null for the only one") for k in ("exact_width", "exact_deficit")])
BOTH = ("possible_widths", "deficit_image")


def as_interval(o):
    for k in BOTH:
        o[k] = {"kind": "interval", "lower": o[k]["members"][0], "upper": o[k]["members"][-1]}


def as_set(o):
    for k in BOTH:
        o[k] = {"kind": "set", "members": sorted({o[k]["lower"], o[k]["upper"]})}


is_set, of_op = lambda o: o["possible_widths"]["kind"] == "set", lambda o, n: o["symbolic_deficit"]["price_row"] == n
single = lambda k: lambda o: o[k]["kind"] == "interval" and o[k]["lower"] == o[k]["upper"]
row("E3-h", "S and D are written as kind", [each("evidence", "an interval for " + n, as_interval, lambda o, n=n: is_set(o) and of_op(o, n)) for n in ("add", "sub")],
    each("evidence", "the largest first", lambda o: [o[k]["members"].reverse() for k in BOTH], is_set),
    each("evidence", "a member twice", lambda o: [o[k]["members"].append(o[k]["members"][-1]) for k in BOTH], lambda o: is_set(o) and len(o["deficit_image"]["members"]) < len(o["possible_widths"]["members"])),
    each("evidence", "members under another name", lambda o: [o[k].update(values=o[k].pop("members")) for k in BOTH], is_set))
row("E3-h", "For every other Sub they are written as kind", each("evidence", "a set", as_set, lambda o: not is_set(o)), [
    each("evidence", "%s %s" % (m, "left out"), lambda o, m=m: [o[k].pop(m, None) for k in BOTH], lambda o: not is_set(o)) for m in ("lower", "upper")],
    [each("evidence", "only lower when both are equal in " + k, lambda o, k=k: o[k].pop("upper"), single(k)) for k in BOTH])


def kinds_differ(o):
    d = o["deficit_image"]
    o["deficit_image"] = {"kind": "interval", "lower": d["members"][0], "upper": d["members"][-1]} if d["kind"] == "set" else {"kind": "set", "members": sorted({d["lower"], d["upper"]})}


row("E3-h", "D always has the kind of S. symbolic_deficit has", [each("evidence", "D in the other kind where S is " + n, kinds_differ, lambda o, s=s: is_set(o) == s) for n, s in (("a set", True), ("an interval", False))],
    members("symbolic", SITE + " visit C operands profile price_row expression"), [put("symbolic", "expression", lambda o: o["expression"].replace(",", ", "), lambda o, n=n: o["price_row"] == n, "a space in the expression of " + n) for n in ("add", "sub")])

# ---------------------------------------------------------------- E3-h, Stage
row("E3-h", "| entry, call | activation", [stage_members("activation definition bindings", of(n), " in " + n) for n in ("entry", "call")], members("parameter", "binder bound_by_commit reference"),
    in_stage("the caller's activation", lambda f: f.update(activation=f["activation"] - 1), of("call")))
row("E3-h", "| literal, local | reference", [stage_members("reference", of(n), " in " + n) for n in ("literal", "local")])
row("E3-h", "| tuple, case | header", [stage_members("header slots reference", of(n), " in " + n) for n in ("tuple", "case")])
in_look = lambda m, how, change, when, note="": in_stage("%s of an access %s%s" % (m, how, note), lambda f: [change(x, m) for x in f["accesses"]], when)
look_members = lambda names, when, note="": [in_look(m, how, change, when, note) for m in names.split() for how, change in (
    ("left out", lambda x, m: x.pop(m)), ("with another value", lambda x, m: x.update({m: other(x[m])})))]
row("E3-h", "| Add, Sub on two naturals | natural, width", [stage_members("natural width binary_digits reference accesses", is_row(n + ".natural"), " in " + n) for n in ("add", "sub")],
    in_stage("the lowest digit first", lambda f: f.update(binary_digits=f["binary_digits"][::-1]), is_row("add.natural", "sub.natural")),
    in_stage("one access when both operands are one value", lambda f: f["accesses"].pop() if f["accesses"][0]["reference"] == f["accesses"][1]["reference"] else None, is_row("add.natural", "sub.natural")),
    look_members("access phase position reference", is_row("add.natural", "sub.natural")))
row("E3-h", "| Compare on two naturals | header", stage_members("header slots reference construction payload_source order_witness", is_row(*COMPARES)), members("payload", "kind reference"))
row("E3-h", "| a wrong kind in Add, Sub, Compare |", [stage_members("construction reference", is_row(n + ".wrong-kind"), " in " + n) for n in ("add", "sub", "compare")])
LOOK = "route result_source reference accesses"
source_kind = lambda when, note="": [in_stage("result_source of another kind" + note, lambda f: f["result_source"].update(kind="other"), when)]
row("E3-h", "| length of a tuple | route", stage_members(LOOK + " arity width", is_row("length.tuple")), source_kind(is_row("length.tuple")))
row("E3-h", "| get inside | route", stage_members(LOOK, is_row("get.inside")), source_kind(is_row("get.inside")), look_members("access phase position index reference obtained_reference", is_row("get.inside")))
row("E3-h", "| get outside | route", stage_members(LOOK, is_row("get.outside")), source_kind(is_row("get.outside")))
row("E3-h", "| a wrong kind in get, length | route", [stage_members(LOOK, is_row(n + ".wrong-kind"), " in " + n) + source_kind(is_row(n + ".wrong-kind"), " in " + n) for n in ("get", "length")])
row("E3-h", "slots are references", [in_stage("contents in " + n, contents, lambda e, r=r: row_of(e) in r and fragment(e, "Stage")["slots"]) for n, r in slot_rows.items()])
method = lambda m: lambda o: o["method"] == m
row("E3-h", "For unequal widths order_witness", members("witness", "method widths digit_reads", method("width")))


def read_on(p, r):
    for w in p["witness"]:
        if w["method"] == "digits" and w["first_difference"]:
            w["digit_reads"].append(dict(w["digit_reads"][-1], index=w["first_difference"] - 1))


digits = method("digits")
row("E3-h", "For equal widths it has method", members("witness", "method first_difference digit_reads", digits), put("witness", "first_difference", lambda o: 0, lambda o: digits(o) and o["first_difference"] is None, "zero for equal numbers"),
    put("witness", "digit_reads", lambda o: o["digit_reads"][::-1], digits, "from the lowest index up"), Fault("reading goes on after the first difference", read_on),
    put("witness", "digit_reads", lambda o: o["digit_reads"][:-2], digits, "the first difference itself is not listed"),
    each("witness", "right before left", lambda o: o["digit_reads"].sort(key=lambda x: (-x["index"], -x["position"])), digits))
row("E3-h", "The digits that Add and Sub read again", [in_stage("they are listed in " + n, lambda f: f.update(digit_reads=[]), is_row(n + ".natural")) for n in ("add", "sub")])

# ---------------------------------------------------------------- E3-h, primitive
with_position = is_row("add.natural", "sub.natural", "add.wrong-kind", "sub.wrong-kind", "compare.wrong-kind")
P = lambda title, change, when: ev(title, lambda e: change(e["primitive"]), lambda e: "primitive" in e and when(e))
row("E3-h", "PROPOSED · primitive has position_check", members("primitive", "position_check result_source route"), [P("no position_check in " + n, lambda o: o.pop("position_check", None), of(n, lambda e: paid(e) and with_position(e))) for n in ("add", "sub", "compare")],
    P("position_check in a paid Compare", lambda o: o.update(position_check="unreached"), lambda e: paid(e) and row_of(e) in COMPARES),
    P("no position_check in a Compare that isn't paid", lambda o: o.pop("position_check"), of("compare", unpaid)))
sized_stop = lambda n: of(n, sized, lambda e: stopped(e, "hold"))
row("E3-h", "Without a Commit the other two are", [P("%s null for a refused %s" % (k, n), lambda o, k=k: o.update({k: None}), of(n, refused)) for k in ("result_source", "route") for n in ("add", "sub", "compare")],
    [P("%s unreached under the hold" % n, lambda o: o.update(route="unreached"), sized_stop(n)) for n in ("add", "sub")],
    [P("a result under the hold in " + n, lambda o: o.update(result_source={"kind": "constructed"}), of(n, lambda e: stopped(e, "hold"))) for n in ("add", "sub", "compare")],
    P("a route under the hold in Compare", lambda o: o.update(route="natural-compare"), of("compare", lambda e: stopped(e, "hold"))))
for begin, rows in (("| Add on two naturals | \"natural-add\"", ("add.natural",)), ("| Sub on two naturals | \"natural-sub\"", ("sub.natural",)), ("| Compare on two naturals | \"natural-compare\"", COMPARES)):
    row("E3-h", begin, P("another route", lambda o: o.update(route="natural"), lambda e, rows=rows: paid(e) and row_of(e) in rows), P("another kind of result_source", lambda o: o["result_source"].update(kind="constructed"), lambda e, rows=rows: paid(e) and row_of(e) in rows))
row("E3-h", "| a wrong kind | \"wrong-kind\" |", [f for n in ("add", "sub", "compare") for f in (P("another route in " + n, lambda o: o.update(route="none"), lambda e, n=n: paid(e) and row_of(e) == n + ".wrong-kind"),
    P("another kind of result_source in " + n, lambda o: o["result_source"].update(kind="none"), lambda e, n=n: paid(e) and row_of(e) == n + ".wrong-kind"))])

# ---------------------------------------------------------------- E3-h, the lines between the events
def subject_now(p, r):
    for x in p["analysis-select"] + p["analysis-subject-cut"]:
        x["subject_prefix_before"] = x["committed_prefix"]


called = lambda x: "callee_activation" in x
row("E3-h", "PROPOSED · Values in the lines between the events", members("structure", "available committed_prefix definition occurrence site visit activation choice subject_prefix_before subject_header subject_origin ready_arguments"),
    put("rule-selection", "committed_prefix", lambda x: x["committed_prefix"] - 1, called, "before the call's Commit"), put("rule-selection", "available", lambda x: [x["available"][0] + 1, x["available"][1]], called, "what was left before the call"),
    put("structure", "choice", lambda x: x["choice"][0], name="the name of the choice alone"), Fault("subject_prefix_before counted again in the later lines", subject_now),
    put("analysis-select", "subject_origin", lambda x: None, lambda x: "origin" in x["subject_origin"], "no origin of a bare none"),
    put("rule-selection", "activation", lambda x: x["callee_activation"], called, "the callee's activation"),
    [each("rejected", "%s without its count" % k, lambda o, k=k: o["failure"].update({k: [o["failure"][k][0], o["failure"][k][2]]}), lambda o: "expected" in o["failure"]) for k in ("expected", "observed")])
select_look = lambda names, a: [each("looked", "%s of %s %s" % (m, a, how), lambda x, m=m, change=change: change(x, m), lambda x: x["phase"] == "AnalysisSelection" and x["access"] == a)
    for m in names.split() for how, change in (("left out", lambda x, m: x.pop(m)), ("with another value", lambda x, m: x.update({m: other(x[m])})))]
branch = lambda x: x["selection"]["kind"] == "branch"
row("E3-h", "| accesses of analysis-select |", select_look("access phase reference", "subject-header"), select_look("access phase reference obtained_reference", "payload-reference"),
    put("analysis-select", "accesses", lambda x: x["accesses"][:1], branch, "one access for a branch"), put("analysis-select", "accesses", lambda x: x["accesses"] * 2, lambda x: x["selection"]["kind"] == "else", "a second access for an else"),
    put("analysis-select", "accesses", lambda x: x["accesses"] * 2, lambda x: x["selection"]["kind"] == "Q-CaseNone", "a second access outside the choice"))
row("E3-h", "| binding of a branch |", members("binding", BINDING), put("binding", "branch_position", lambda o: o["branch_position"] + 1, name="positions from one"))
row("E3-h", "| access of a head |", members("headlook", "access phase parameter_position payload_depth reference"))


def rows_of(k, title, change):
    """the rows of substitution, or those of discarded_bindings"""
    def run(p, r):
        for x in p["selected"] if k == "substitution" else p["rejected"]:
            for o in x[k]:
                change(o)
    return Fault("%s in %s" % (title, k), run)


KINDS = ("substitution", "discarded_bindings")
row("E3-h", "| row of substitution or discarded_bindings |", [rows_of(k, "%s %s" % (m, how), lambda o, m=m, change=change: change(o, m)) for k in KINDS for m in ROW.split()
    for how, change in (("left out", lambda x, m: x.pop(m)), ("with another value", lambda x, m: x.update({m: other(x[m])})))], [rows_of(k, "argument_origin left out", lambda o: o.pop("argument_origin", None)) for k in KINDS],
    rows_of(KINDS[0], "the caller's activation", lambda o: o.update(activation=o["argument_paid_event"]["activation"])))
look_is = lambda a: lambda o: o["access"] == a
word = lambda a: put("headlook", "access", lambda o: "look", look_is(a), "another word")


def looks(title, change):
    """change the list of accesses of a head"""
    def run(p, r):
        for x in p["selected"] + p["rejected"]:
            x["accesses"] = change(x)
    return Fault(title, run)


less = lambda a: looks("no " + a, lambda x: [y for y in x["accesses"] if y["access"] != a])
row("E3-h", "A constructor in a head gives the access", less("pattern-header"), word("pattern-header"), out("headlook", "header", look_is("pattern-header")))
row("E3-h", "If the tag matches, \"pattern-payload-reference\" follows", less("pattern-payload-reference"), word("pattern-payload-reference"), out("headlook", "obtained_reference"),
    put("headlook", "payload_depth", lambda o: o["payload_depth"] + 1, look_is("pattern-payload-reference"), "one deeper"),
    each("rejected", "also if the tag differs", lambda x: x["accesses"].append(dict(x["accesses"][-1], access="pattern-payload-reference")), lambda x: x["failure"]["reason"] == "different-tag"))
row("E3-h", "A constructor without a child then gives", less("empty-payload-header"), word("empty-payload-header"), out("headlook", "header", look_is("empty-payload-header")),
    put("headlook", "payload_depth", lambda o: o["payload_depth"] - 1, look_is("empty-payload-header"), "at the same depth"))
bound_rows = lambda x: x.get("substitution", x.get("discarded_bindings"))
row("E3-h", "A variable gives no access", looks("it gives one", lambda x: x["accesses"] + [{"access": "variable", "phase": "RuleSelection", "reference": o["reference"]} for o in bound_rows(x)]))
row("E3-h", "Rows and accesses stand in the order", looks("the last access first", lambda x: x["accesses"][::-1]),
    F("the last row first", lambda p: [bound_rows(x).reverse() for x in p["selected"] + p["rejected"]]))
row("E3-h", "PROPOSED · The public-projection line has", members("public-projection", "batch start observer kind projection private_projection_accesses"), add("public-projection", "start_context", {}))
row("E3-h", "An access has access, phase", members("look", "access phase observer reference failure_argument"), add("look", "failure_argument", 1, name="failure_argument for a result"))
row("E3-h", "A \"construction-slot\" has also position", members("look", "position obtained_reference"), put("look", "position", lambda o: o["position"] - 1, name="positions from zero"),
    put("look", "reference", lambda o: o["obtained_reference"], lambda o: "obtained_reference" in o, "it names the value in the slot"))

# ---------------------------------------------------------------- E3-h, the example: only a document with its start can test these sentences
EXAMPLE = {}


def as_example(d):
    return type(d) is dict and bool(EXAMPLE) and {k: v for k, v in d.items() if k not in ("batch", "start")} == {k: v for k, v in EXAMPLE.items() if k not in ("batch", "start")}


def example(title, change):
    def run(p, r):
        if as_example(r.doc) and r.observer == "ordinary":
            change(p.lines)
    return Fault(title, run)


row("E3-h", "This start is run with the observer ordinary", example("d calls nothing", lambda x: x.pop(3)))
row("E3-h", "The first head of f does not fit", example("the first head fits", lambda x: x[4].update(rejected=[])), example("1+1 is not paid", lambda x: x.pop(7)))
row("E3-h", "Then no construction is left", example("the tuple is paid", lambda x: x[8].update(phase="Commit")))
row("E3-h", '{"admissions":{"h":"u"},"batch":"E3H"', example("another record for this start", lambda x: x.clear()))
row("E3-h", "The record has ten lines", example("nine lines", lambda x: x.pop(1)), example("eleven lines", lambda x: x.append(x[-1])))
row("E3-h", "These are the fifth, a rule selection", example("no rule selection", lambda x: x.pop(4)))
for i, begin in ((4, '{"activation":1,"available":[94,2]'), (7, '{"activation":2,"attempted_debit":[24,2]'), (8, '{"activation":1,"attempted_debit":null')):
    row("E3-h", begin, example("another value in this line", lambda x, i=i: x[i].update(activation=9)))


# ---------------------------------------------------------------- the runner
DATA = []


def prepare(folder, page):
    records, refusals = load(folder)
    EXAMPLE.clear()
    text = page.split("## E3-h", 1)[-1]
    if "~~~json\n" in text:
        EXAMPLE.update(json.loads(text.split("~~~json\n")[1].split("~~~")[0]))
    DATA[:] = records + refusals
    for r in DATA:
        if not r.refusal:
            parts = Parts(parse(r.text))
            for line in parts.lines:                           # one start_context for the whole record: less to copy
                line["start_context"] = parts.lines[0].get("start_context")
            if parts.lines[0]["kind"] == "pre-entry":
                parts.lines[0].pop("start_context")
            else:
                parts.lines[-1].pop("start_context")
            r.dump, r.has = pickle.dumps(parts, 5), parts


def notice(k):
    """the documents that notice fault k"""
    f, seen = FAULTS[k], {}
    for r in DATA:
        if r.refusal != f.refusal or r.name in seen:           # one observer is enough
            continue
        if f.refusal:
            after = f.broken(r.text, r.doc, r)
        elif f.one:                                            # cheap: a changed copy of one object is enough
            names, change, when = f.one
            for o in (o for x in names for o in r.has.get(x, ())):
                if when is None or when(o):
                    new = pickle.loads(pickle.dumps(o, 5))
                    change(new)
                    if new != o:
                        seen[r.name] = len(r.text)
                        break
            continue
        else:
            parts = pickle.loads(r.dump)
            after = f.change(parts, r)
            if type(after) is not str:                         # cheap first: most faults leave most records alone
                after = printed(parts.lines) if parts.lines != r.has.lines else None
            after = None if after == r.text else after
        if after is not None:
            seen[r.name] = len(r.text)
    return seen


def check(job):
    """the fault really changes the bytes of this document: the whole record is printed and compared"""
    k, name = job
    return k, name, any(FAULTS[k].broken(r.text, r.doc, r) is not None for r in DATA if r.name == name and r.refusal == FAULTS[k].refusal)


def choose(sets, used):
    """documents that together notice every fault: greedy, then the least used and smallest; at most MOST where that is enough"""
    size, everyone = {n: s for x in sets for n, s in x.items()}, len({n for x in sets for n in x})
    little = [{n: s for n, s in x.items() if s <= LITTLE} for x in sets]
    if all(little) and len(cover(little, used, size)) <= MOST:  # without the longest records where that works
        sets, size = little, {n: s for n, s in size.items() if s <= LITTLE}
    chosen = cover(sets, used, size)
    if len(chosen) > MOST:
        chosen = fewest(sets, size) or chosen
    if len(chosen) < 3:                                        # a second or third one costs little and spreads the choice
        chosen += sorted(set(size) - set(chosen), key=lambda n: (used[n], size[n], n))[:3 - len(chosen)]
    used.update(chosen)
    return chosen, everyone


def fewest(sets, size):
    """a choice of at most MOST that notices all, if there is one; None also when STEPS are used up, which is printed"""
    steps = [0]

    def search(left, chosen):
        steps[0] += 1
        if steps[0] > STEPS:
            return None
        if not left:
            return chosen
        if len(chosen) == MOST:
            return None
        rare = min(left, key=lambda s: (len(s), sorted(s)))
        for n in sorted(rare, key=lambda n: (-sum(n in s for s in left), size[n], n)):
            found = search([s for s in left if n not in s], chosen + [n])
            if found:
                return found
        return None
    small = [s for s in map(frozenset, sets)]
    small = [s for s in set(small) if not any(t < s for t in small)]
    found = search(sorted(small, key=sorted), [])
    if not found:
        print("    no choice of %d documents notices all (%s, %d steps)" % (MOST, "CAPPED" if steps[0] > STEPS else "all tried", steps[0]))
    return found


def cover(sets, used, size):
    left, chosen = list(range(len(sets))), []
    while left:
        best = min(size, key=lambda n: (-sum(n in sets[i] for i in left), used[n], size[n], n))
        chosen.append(best)
        left = [i for i in left if best not in sets[i]]
    for n in list(chosen):                                     # one that the others make needless
        if all(any(m in s for m in chosen if m != n) for s in sets):
            chosen.remove(n)
    return chosen


def main(argv):
    if len(argv) != 3:
        raise SystemExit(__doc__)
    folder, page = Path(argv[0]), open(argv[1], encoding="utf-8").read()
    spec = importlib.util.spec_from_file_location("sentences", folder / "sentences.py")
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    prepare(folder, page)
    pool = multiprocessing.get_context("fork").Pool(4)
    noticed = pool.map(notice, range(len(FAULTS)), 1)
    number = {id(f): i for i, f in enumerate(FAULTS)}
    old = {(r["section"], r["words"]): r for r in map(json.loads, open(folder / "sentences.jsonl", encoding="utf-8"))}
    elsewhere = {words: r for (_, words), r in old.items()}
    used, met, rows, bad, wide = collections.Counter(), set(), [], 0, 0
    count, checks = collections.Counter(), []
    for section, words in dict.fromkeys(tool.sentences(page)):
        hit = [(i, t) for i, t in enumerate(TABLE) if t[0] == section and (words == t[1] if t[1].startswith("~~~") else words.startswith(t[1]))]
        if len(hit) > 1:
            raise SystemExit("two rows of the table fit: %s" % words)
        if not hit:
            if (section, words) in old:
                rows.append(old[section, words])
                count["kept"] += 1
            elif words in elsewhere:                           # the same words in another section: the same tests, a row of its own
                rows.append(dict(elsewhere[words], section=section))
                count["moved"] += 1
                print("MOVED  %s: %s" % (section, words))
            else:
                bad += 1
                print("NOT IN THE TABLE  %s: %s" % (section, words))
            continue
        i, (_, begin, word, faults) = hit[0]
        met.add(i)
        if word:
            if word not in tool.WHY:
                raise SystemExit("no such word: " + word)
            rows.append({"section": section, "words": words, "why": word})
            count["why"] += 1
            continue
        sets = [noticed[number[id(f)]] for f in faults]
        print("%s: %s" % (section, words[:150]))
        for f, s in zip(faults, sets):
            print("    %4d  %s" % (len(s), f.name) + ("" if s else "      NOTICED BY NONE"))
        if not all(sets):
            bad += 1
            count["untested"] += 1
            rows.append({"section": section, "words": words, "tests": []})
            continue
        chosen, all_of_them = choose(sets, used)
        wide += len(chosen) > MOST
        checks += [(number[id(f)], n) for f, s in zip(faults, sets) for n in chosen if n in s]
        r = {"section": section, "words": words, "tests": chosen}
        if all_of_them > len(chosen):
            r["and_more"] = all_of_them - len(chosen)
        rows.append(r)
        count["tested"] += 1
    for k, name, changed in pool.imap(check, checks, 16):
        if not changed:
            bad += 1
            print("NOT IN THE BYTES  %s: %s" % (name, FAULTS[k].name))
    pool.close()
    for i, t in enumerate(TABLE):
        if i not in met:
            print("not on this page: %s: %s" % t[:2])
    with open(argv[2], "w", encoding="utf-8", newline="\n") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    print("%d faults, %d of them noticed by none; %d rows: %d kept, %d moved, %d with new tests (%d with more than %d documents), %d with a reason, %d untested" % (
        len(FAULTS), sum(not s for s in noticed), len(rows), count["kept"], count["moved"], count["tested"], wide, MOST, count["why"], count["untested"]))
    print("%d pairs of a fault and a chosen document checked in the bytes" % len(checks))
    return int(bool(bad) or any(not s for s in noticed))


if __name__ == "__main__":
    sys.modules["faults"] = sys.modules["__main__"]
    sys.exit(main(sys.argv[1:]))
