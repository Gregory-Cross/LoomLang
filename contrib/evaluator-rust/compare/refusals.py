"""Documents that mostly must not run: random programs with one to three faults put into them.

    LOOM_REFERENCE=PATH python3 -B refusals.py [DOCUMENTS] [FIRST SEED]

It compares the kind of refusal, the exact number of grounds, and the whole report when there is
one ground. The faults cover every row of the table in EDITION.md E3-d, the document rules, and
the JSON reader. The outcomes are counted by kind, and every cause of the table has to occur.
"""

import json
import random
import re
import sys
from collections import Counter
from multiprocessing import Pool

from evaluators import EDITION, reference, rust
from generate import Generator, spell
from random_programs import kind


class Faults:
    """Changes a document in place. A change that does not apply does nothing."""

    def __init__(self, document, r):
        self.d, self.r = document, r
        self.definitions = document["program"]["definitions"]
        self.top = self.definitions[document["program"]["entry"]]
        document["declarations"] = [list(p) for p in dict(document["declarations"]).items()]

    def pick(self, items):
        items = list(items)
        return self.r.choice(items) if items else None

    def forms(self, *kinds):
        """Written sites of these kinds, as (definition, sites, name, form)."""
        for name, definition in self.definitions.items():
            for site, form in definition["sites"].items():
                if form[0] in kinds:
                    yield name, definition["sites"], site, form

    def patterns(self, *kinds):
        """Written patterns, inner ones too, each with its head."""
        for definition in self.definitions.values():
            for rule in definition.get("rules", ()):
                for pattern in rule["patterns"]:
                    while True:
                        if pattern[0] in kinds:
                            yield rule["patterns"], pattern
                        if pattern[0] == "var" or not pattern[3]:
                            break
                        pattern = pattern[3][0]

    def number(self):
        return self.r.choice([0, 1, 2, 3, 4, 7, 10**20])

    def name(self):
        return self.r.choice(["ghost", "a", "b", "list", "option", "order", "truth", ""])

    # Grounds against entry.

    def grant(self):
        for axis in self.r.choice([["W"], ["C"], ["W", "C"]]):
            self.d["grant"].pop(axis, None)

    def offered(self):
        self.d["offered"] = ["nobody"]

    def selection(self):
        chosen = list(self.d["selection"])
        structural = [[d, s] for d, _, s, _ in self.forms("let", "case_of")]
        structural += [[d, "entry"] for d in self.definitions]
        chosen[:2] = self.r.choice([chosen[:2], ["nobody", "n0"], [chosen[0], "nobody"],
                                    *[self.r.choice(structural)] * 2])
        chosen[2] = self.r.choice([0, 0, 1, 2])
        self.d["selection"] = chosen

    def declare(self):
        self.d["declarations"].insert(self.r.randrange(len(self.d["declarations"]) + 1),
                                      [self.name(), self.number()])

    def declare_again(self):
        declared = self.pick(self.d["declarations"])
        if declared:
            self.d["declarations"].append([declared[0], self.r.choice([declared[1], self.number()])])

    def undeclare(self):
        if self.d["declarations"]:
            self.d["declarations"].pop(self.r.randrange(len(self.d["declarations"])))

    def recount(self):
        declared = self.pick(self.d["declarations"])
        if declared:
            declared[1] = self.number()

    def stored_case(self):
        entry = self.pick(e for e in self.d["pool"].values() if isinstance(e, list) and e[0] == "case")
        if entry:
            i = self.r.choice([1, 2, 3])
            entry[i] = self.name() if i == 1 else self.number()

    def constructor(self):
        found = self.pick(self.forms("case"))
        if found:
            i = self.r.choice([1, 2])
            found[3][i] = self.name() if i == 1 else self.number()

    def analysis(self):
        found = self.pick(self.forms("case_of"))
        if not found:
            return
        _, sites, name, form = found
        change = self.r.randrange(5)
        if change == 0:
            form[2] = self.name()
        elif change == 1 and form[3]:
            self.r.choice(form[3])[0] = self.number()
        elif change == 2:
            form[4] = None
        elif change == 3 and form[3]:
            sites["again"] = ["literal", self.pick(self.d["pool"])]
            form[3].append([self.r.choice(form[3])[0], "again"])
        elif change == 4 and form[3]:
            form[3].pop()

    def no_rules(self):
        definition = self.pick(d for d in self.definitions.values() if "rules" in d)
        if definition:
            definition["rules"], definition["sites"] = [], {}

    def head(self):
        found = self.pick(self.patterns("var", "con"))
        if found and self.r.random() < 0.5:
            found[0].append(["var", "extra"])
        elif found and found[0]:
            found[0].pop()

    def pattern(self):
        found = self.pick(self.patterns("con"))
        if found:
            i = self.r.choice([1, 2])
            found[1][i] = self.name() if i == 1 else self.number()

    def variable(self):
        found = self.pick(self.patterns("var"))
        if found:
            found[1][1] = self.pick(p[1] for h, p in self.patterns("var") if h is found[0])

    def unused_rules(self):
        self.definitions["unused"] = {
            "parameters": ["p"] * self.r.randrange(2),
            "sites": {"n": ["literal", self.pick(self.d["pool"])]},
            "rules": [{"patterns": [["var", "x"]], "body": "n"}],
        }

    def profile(self):
        others = ["a3a-pair", "a3a-pair", "a3b-pair", "a3b-pair"]
        self.d["context"]["descriptors"]["profile"] = self.r.choice(others)

    def operand(self):
        """An analysis under a primitive, perhaps through lets."""
        found = self.pick(self.forms("prim", "get", "length"))
        if not found:
            return
        _, sites, name, form = found
        label = self.pick(self.d["pool"])
        sites["subject"] = sites["other"] = ["literal", label]
        sites["analysis"] = ["case_of", "subject", "order", [], "other"]
        operand = "analysis"
        for i in range(self.r.randrange(3)):
            sites[f"let{i}"] = ["let", f"first{i}", operand]
            sites[f"first{i}"] = ["literal", label]
            operand = f"let{i}"
        if form[0] == "length":
            form[1] = operand
        elif form[0] == "get":
            form[self.r.choice([1, 2])] = operand
        else:
            form[2][self.r.randrange(2)] = operand
        self.prune(sites)

    def operand_in_a_rule(self):
        """The same in a rule that comes just before or just after a head of variables. Only the
        rules through that head count as live."""
        definition = self.pick(d for d in self.definitions.values() if "rules" in d)
        if not definition:
            return
        label = self.pick(self.d["pool"])
        definition["sites"] |= {
            "sure": ["literal", label], "bad": ["length", "analysis"],
            "analysis": ["case_of", "subject", "order", [], "other"],
            "subject": ["literal", label], "other": ["literal", label],
        }
        head = [["var", f"v{i}"] for i in range(len(definition["parameters"]))]
        bodies = self.r.choice([["sure", "bad"], ["sure", "bad"], ["bad", "sure"]])
        definition["rules"] += [{"patterns": head, "body": body} for body in bodies]

    # Document errors.

    def prune(self, sites):
        """Removes the sites that no form, root or rule names any more."""
        definition = next(d for d in self.definitions.values() if d["sites"] is sites)
        while True:
            named = json.dumps([sites, definition.get("root"), definition.get("rules")])
            idle = [s for s in sites if named.count(json.dumps(s)) == 1]
            if not idle:
                return
            for site in idle:
                del sites[site]

    def objects(self):
        d = self.d
        yield from [d, d["context"], d["context"]["descriptors"], d["program"], d["grant"]]
        yield from self.definitions.values()
        yield from (rule for x in self.definitions.values() for rule in x.get("rules", ()))
        if isinstance(d["context"]["schedule"], dict):
            yield d["context"]["schedule"]

    def remove_member(self):
        members = self.pick(self.objects())
        if members:
            del members[self.pick(members)]

    def extra_member(self):
        self.pick(self.objects())[self.r.choice(["extra", "root", "rules", "W"])] = self.r.choice([[], 0, "n0"])

    def other_shape(self):
        members = self.pick(self.objects())
        if members:
            members[self.pick(members)] = self.r.choice([None, 0, "x", [], {}, [["a"]], [[]]])

    def bad_name(self):
        self.pick(self.definitions.values())["parameters"][:1] = [
            self.r.choice(["a.b", "", "entry", "n0", "n1"])]

    def rename_site(self):
        found = self.pick(self.forms("literal", "local", "tuple", "call"))
        if found:
            _, sites, name, form = found
            new = self.r.choice(["a.b", "", "entry", "p", "q", "fresh"])
            text = json.dumps(self.d["program"]).replace(json.dumps(name), json.dumps(new))
            self.d["program"] = json.loads(text)

    def pool_reference(self):
        entry = self.pick(e for e in self.d["pool"].values() if isinstance(e, list) and e[0] != "natural")
        new = self.r.choice(["nowhere", self.pick(self.d["pool"])])
        if entry and entry[0] == "case":
            entry[4] = new
        elif entry:
            entry[1].append(new)

    def pool_twice(self):
        label = self.pick(self.d["pool"])
        content = self.d["pool"][label]
        if isinstance(content, int) and self.r.random() < 0.7:
            digits = bin(content)[:1:-1]
            content = ["natural", len(digits), digits]
        self.d["pool"]["twice"] = content

    def natural(self):
        self.d["pool"]["number"] = ["natural", *self.r.choice(
            [[3, "11"], [2, "10"], [0, ""], [1, "2"], [1, "0"], [12, "000000000001"], ["1", "1"]])]

    def reference(self):
        found = self.pick(self.forms("tuple", "call", "prim", "get", "let", "case", "length"))
        if not found:
            return
        _, sites, name, form = found
        other = self.pick(sites)
        if form[0] in ("get", "let", "length"):
            form[1] = other
        elif form[0] == "case":
            form[3] = other
        elif form[0] == "tuple":
            form[1].append(other)
        elif form[2]:
            form[2][0] = other

    def share(self):
        found = self.pick(self.forms("get", "prim"))
        if found and found[3][0] == "get":
            found[3][2] = found[3][1]
        elif found:
            found[3][2][1] = found[3][2][0]
        if found and self.r.random() < 0.7:
            self.prune(found[1])

    def idle_site(self):
        self.pick(self.definitions.values())["sites"]["idle"] = ["literal", self.pick(self.d["pool"])]

    def binder(self):
        """Another binder of the same definition, in scope or not, or no binder at all."""
        found = self.pick(self.forms("local"))
        if not found:
            return
        name, sites, _, form = found
        definition = self.definitions[name]
        texts = [f"{name}.{parameter}" for parameter in definition["parameters"]]
        texts += [f"{name}.{site}" for site, f in sites.items() if f[0] in ("let", "case_of")]
        texts += [f"{name}.{site}.b{self.r.randrange(3)}" for site, f in sites.items() if f[0] == "case_of"]
        texts += [f"{name}.r{i}.{x}" for i in range(len(definition.get("rules", ()))) for x in "xyz"]
        texts += self.r.choice([[], ["x"], ["nobody.p"], [f"{name}.r00.x"], [f"{name}.{form[1]}"]])
        form[1] = self.r.choice(texts)

    def call(self):
        found = self.pick(self.forms("call"))
        if found:
            _, sites, _, form = found
            change = self.r.randrange(4)
            if change == 0:
                form[1] = self.r.choice(["nobody", *self.definitions])
            elif change == 1:
                form[2].pop()
                self.prune(sites)
            elif change == 2:
                sites["more"] = ["literal", self.pick(self.d["pool"])]
                form[2].append("more")

    def other_form(self):
        found = self.pick(self.forms("literal"))
        if found:
            _, sites, name, _ = found
            sites[name] = self.r.choice([
                ["literal", "nowhere"], ["literal"], [], "literal", ["prim", "mul", [name, name]],
                ["tuple", []], ["tuple", None], ["case_of", name, "order", [], None], ["get", name],
                ["length", name], ["local", None], ["call", "nobody", []], ["literal", None],
            ])

    def schedule(self):
        target = list(self.d["selection"])
        target[:2] = self.r.choice([target[:2], *[[d, s] for d, _, s, _ in self.forms("let", "case_of")],
                                    ["nobody", "n0"], *[[d, "entry"] for d in self.definitions]])
        target[2] = self.r.choice([0, 1, 1, 2])
        after = self.r.choice(["before-quote", "hold", "commit", "commit", "after"])
        self.d["context"]["schedule"] = {"selection": target, "after": after, "cause": "x"}
        if self.r.random() < 0.1:
            self.d["context"]["schedule"] = self.r.choice(["", "none", None, [], target])

    def entry(self):
        self.d["program"]["entry"] = self.r.choice(["nobody", *self.definitions])

    def fixed_text(self):
        context, descriptors = self.d["context"], self.d["context"]["descriptors"]
        where, member = self.r.choice([(context, "scope"), (context, "export"), (descriptors, "profile"),
                                       (descriptors, "canonical"), (descriptors, "hash")])
        where[member] = self.r.choice(["", "x", "no-pair", "K0", "H0", "K1", "h0", "K0 "])

    def handles(self):
        change = self.r.randrange(4)
        if change == 0:
            self.d["offered"] = self.r.choice([[], ["h0", "h0"], "h0", [0]])
        elif change == 1:
            self.d["admissions"]["h9"] = "nowhere"
        elif change == 2:
            self.d["builtin_pool"].append("nowhere")
        else:
            self.d["builtin_pool"] = [self.pick(self.d["pool"]) for _ in range(4)]

    def nesting(self):
        """An unused pattern that opens up to 80 arrays and objects at once. More than 64 are an error."""
        pattern = self.r.choice([["var", "x"], ["con", "order", 0, []]])
        for _ in range(self.r.choice([26, 27, 28, 29, 36])):
            pattern = ["con", "order", 1, [pattern]]
        self.definitions["deep"] = {
            "parameters": ["p"], "sites": {"n": ["literal", self.pick(self.d["pool"])]},
            "rules": [{"patterns": [pattern], "body": "n"}],
        }

    def choice_name(self):
        self.d["declarations"].append([self.r.choice(["a.b", "(", ")", ",", "⟨", "x⟩", "ok"]), 2])


GROUNDS = ["grant", "offered", "selection", "declare", "declare_again", "undeclare", "recount",
           "stored_case", "constructor", "analysis", "no_rules", "head", "pattern", "variable",
           "unused_rules", "profile", "operand", "operand_in_a_rule"]
ERRORS = ["remove_member", "extra_member", "other_shape", "bad_name", "rename_site", "pool_reference",
          "pool_twice", "natural", "reference", "share", "idle_site", *["binder"] * 5, "call", "other_form",
          "schedule", "entry", "fixed_text", "handles", "choice_name", "nesting"]


def damage(text, r):
    """One change of the bytes, for the JSON reader."""
    i = r.randrange(len(text))
    numerals = [m.start() for m in re.finditer(rb"(?<=[:,\[ ])\d", text)]
    strings = [m.start() for m in re.finditer(rb'"', text)]
    n, q = (r.choice(numerals) if numerals else i), r.choice(strings)
    return r.choice([
        lambda: text[:i] + text[i + 1:],
        lambda: text[:i] + bytes([r.randrange(256)]) + text[i:],
        lambda: text[:i] + r.choice([b'"', b",", b"]", b"}", b"[", b"{", b":", b" ", b"\n", b"0"]) + text[i:],
        lambda: text[:n] + r.choice([b"0", b"-", b"+", b"00", b" ", b"1.", b"0x"]) + text[n:],
        lambda: text[:n + 1] + r.choice([b".0", b"e1", b"E1", b"_0", b" 0"]) + text[n + 1:],
        lambda: text[:n] + r.choice([b"true", b"null", b"NaN", b"[]"]) + text[n + 1:],
        lambda: text[:q + 1] + r.choice([b"\\n", b"\\u0061", b"\\\"", b"\t", b"\x7f", b"\xc3", b"\xed\xa0\x80",
                                         b"\xc0\x80", "é".encode(), b"\x00", b"\xf4\x90\x80\x80"]) + text[q + 1:],
        lambda: r.choice([b"\xef\xbb\xbf", b" ", b"\n", b"\x0b", b"\xa0", b"\x00"]) + text,
        lambda: text + r.choice([b"\n", b" \t\r\n", b"\x00", b",", b"{}", b"\x0c"]),
        lambda: text[:i],
        lambda: text.replace(b'"start":', b'"start":"s","start":', 1),
    ])()


def make(seed):
    r = random.Random(f"faults/{seed}")
    profile = r.choice(["a3a-pair", "a3b-pair", "a3b-pair"])
    document = Generator(seed, profile).document("s")
    document["grant"] = {"W": r.randrange(300), "C": r.randrange(60)}
    faults = Faults(document, r)
    style = r.random()
    if style < 0.6:
        names = r.choices(GROUNDS, k=r.choice([1, 1, 1, 2, 3]))
    elif style < 0.85:
        names = r.choices(ERRORS, k=1)
    else:
        return spell(document, r) if r.random() < 0.02 else damage(spell(document, r), r)
    for name in names:
        getattr(faults, name)()
    return spell(document, r)


def cases(seed):
    """Each case is (title, document, linked-exact or not, the reference's answer, its records)."""
    text = make(seed)
    for title, linked in (("ordinary", False), ("linked-exact", True)):
        yield title, text, linked, *reference(text, linked)


def compare(seed):
    rows, wrong = [], []
    for title, text, linked, theirs, _ in cases(seed):
        ours = rust(text, linked)
        rows.append(kind(theirs))
        if ours != theirs:
            wrong.append((seed, title, ours, theirs))
    return rows, wrong


def main():
    documents = int(sys.argv[1]) if len(sys.argv) > 1 else 6000
    first = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    outcomes, faults = Counter(), []
    with Pool() as pool:
        for rows, wrong in pool.imap(compare, range(first, first + documents), chunksize=16):
            outcomes.update(rows)
            faults += wrong
    for outcome, count in sorted(outcomes.items()):
        print(f"{count:7}  {outcome}")
    print("Differences:", len(faults))
    for seed, title, ours, theirs in faults[:12]:
        print(f"  seed {seed}, {title}")
        print(f"    here       {json.dumps(ours, ensure_ascii=False)[:500]}")
        print(f"    reference  {json.dumps(theirs, ensure_ascii=False)[:500]}")
    table = (EDITION / "EDITION.md").read_text().split("## E3-d")[1].split("## E3-e")[0]
    causes = {cause for row in re.findall(r"^\| (?:configuration|admission|profile) \| ([^|]*) \|", table, re.M)
              for cause in row.strip().split(" or ")}
    missing = {cause for cause in causes if not outcomes[f"report: {cause}"]}
    print(f"Causes of the table seen as the only ground: {len(causes) - len(missing)} of {len(causes)}", *missing)
    sys.exit(1 if faults or missing or not causes else 0)


if __name__ == "__main__":
    main()
