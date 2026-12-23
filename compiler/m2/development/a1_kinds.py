"""The profile a2-pair (none, wrong kinds, get and length) against the frozen table E2-A2B. python -B a1_kinds.py NEW_FOLDER

Hold the shared build and run slots and the memory cap. Every control of the table runs here, for each observer. A program that is entered, or stopped by a report, must give the frozen stream byte for byte, with the frozen counts exactly. A
refused document must give exit 2, no output, and the words that WORDS has for it. If the emitter takes the refused start, the image is its
own; else the frozen offer goes to the image of ZEntry. A start without an offer must stop the emitter with the words in STOPPED.
The frames are not measured, so this is no purchase. The twins are images whose runtime has an edited text. What they must print is made
here from the frozen stream and from the pages (S2 2.2 and O11 to O13; the edition of E3), not taken from a run.
"""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine"), str(HERE.parent)]
import a1_compare
import a1_emit
import a1_form
import a1_offer
from a1_form import GUARD, Row, balanced, pick

ROWS = a1_form.table("E2-A2B")
DECODER = "invalid M1-offer-1 envelope"
TWO = "the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined"
WORDS = {
    DECODER: "ZAdmission ZBadMode ZBadPayload ZBadSelect ZBadTuple ZBuiltins ZCaseCycle ZCasePool ZDeclList ZDeclNonempty ZDistinct ZDistinctCase ZDual "
             "ZExtraOffer ZFixture ZGuard ZLateRepeat ZNoArray ZNoString ZNumeral ZReading ZRepeat ZRepeatCase ZRule ZStatement ZTimer",
    "catalogue: a label occurs twice": "ZDuplicateKey",
    "catalogue: a slot names no entry": "ZBadEdge ZBadPlusAbsent ZEscapedEdge ZFirstMissing ZLateEdge ZLongEdge",
    "catalogue: an entry contains itself": "ZSelf ZTwoCycle",
    "catalogue: two entries hold one value": "ZEqualNat ZEqualTuple",
    "catalogue: a handle names no entry": "ZBadTarget",
    TWO: "ZBadChoice ZBadNumber ZBothSelect ZNoMapNoC ZTruthNoMap ZTwoRows a2getAbsent a2lengthAbsent",
}
STOPPED = {"ZAnalysis": "analysis not supported yet", "ZBadDiagnostic": "Read child", "ZBadEntry": "Read unary definition", "ZSharedSite": "Read child",
           "ZEmptyCall": "Read zero call arity outside A-1", "ZGateFirst": "Subject pool value", "ZInvalidLiteral": "Subject reference absent",
           "ZLoop": "Read E2 form", "ZPrim": "Read form"}


def refusals():
    """Every refused row of the table: the reference's text has the words above."""
    hand, bad = {c: t for t, names in WORDS.items() for c in names.split()}, []
    refused = {r["control"] for r in ROWS if r["exit"]}
    if refused != set(hand) | set(STOPPED):
        bad.append(["controls", sorted(refused ^ (set(hand) | set(STOPPED)))])
    for r in ROWS:
        if not r["exit"]:
            continue
        if r["control"] in STOPPED:
            got = a1_compare.build_refusal(r, Row(r).start)
            if not (got["row_pass"] is True and got["reason"].startswith(STOPPED[r["control"]])):
                bad.append([r["control"], got["reason"]])
        else:
            child, text = a1_compare.matching(a1_compare.REFUSALS, r, a1_form.FROZEN)
            seen = (child or b"m1 child: " + text.encode() + b"\r\n").decode()
            if seen != "m1 child: " + hand[r["control"]] + "\r\n":
                bad.append([r["control"], seen])
    return sum(bool(r["exit"]) for r in ROWS), bad


def chosen():
    """The rows that run, each control once for each observer. In production if the table has it."""
    rows = [Row(r) for r in ROWS if r["control"] not in STOPPED]
    has = {r.row["control"] for r in rows if r.row["build_mode"] == "production"}
    return [r for r in rows if (r.row["build_mode"] == "production") == (r.row["control"] in has)]


class Healed:
    """The image of a refused start without its fault. The frozen offers of two controls have the subject of this start, and the child compares
    subjects before it checks the catalogue. The page's record has no pool, so a repeated label leaves the subject as it is."""
    def __init__(self, row, **change):
        self.start = a1_emit.written(dict(json.loads(row.start), **change))
        self.row = dict(source=dict(sha256="healed " + row.row["control"]))


def job(row):
    if not row.row["exit"]:
        return row.name, row, [], 0, "", balanced(*row.triples()[-1]), row.stream
    control = row.row["control"]
    try:
        a1_emit.emit(row.start, row.row["build_mode"])
        if control == "ZBadTarget":
            row.image = Healed(row, admissions=dict(h0="n"))
    except ValueError:
        row.image = Healed(row) if control == "ZDuplicateKey" else pick("ZEntry", row.row["build_mode"], table=ROWS)
    words = {c: t for t, names in WORDS.items() for c in names.split()}[control]
    return row.name, row, [], 2, "m1 child: %s\n" % words, balanced(0, 0, 0), b""


def third(row):
    """A row whose image spells as edition E3 does. The frozen stream, in the spelling of E3 (EDITION.md, E3-c): the hold of every event has
    one name, a check of the pair that fails on work also says whether the construction was affordable, and no header has `builtin_none`."""
    left, lines = json.loads(row.start)["grant"]["C"], []
    for line in row.stream.replace(b'"phase":"Hold"', b'"phase":"FullHold"').replace(b'"builtin_none":true,', b"").splitlines(keepends=True):
        record = json.loads(line)
        if record["kind"] == "private-event":
            can = b"true" if record["requested"][1] <= left else b"false"
            line = line.replace(b'{"phase":"PairCheck","work_affordable":false}', b'{"construction_affordable":%s,"phase":"PairCheck","work_affordable":false}' % can)
            left -= sum(f["debit"][1] for f in record["fragments"] if f["phase"] == "Commit")
        lines.append(line)
    spell = "static bool third(const run *r) { return r->im->edition==%d; }"
    return "in the spelling of E3: " + row.row["control"], [("m1_records.c", spell % 3, spell % 2)], row, 0, "", balanced(*row.triples()[-1]), b"".join(lines)


class Own:
    """A start of our own, for a case that no control of this part has."""
    def __init__(self, name, start):
        self.name, self.image, self.start = name, self, a1_offer.raw(start)
        self.row = dict(source=dict(sha256="own " + name), build_mode="development")
        self.offer = a1_offer.offer(start, a1_offer.subject(start))


def pools():
    """The pool's own empty tuple is the slot of none."""
    return Own("the pool's own empty tuple", a1_offer.start(
        dict(e=a1_offer.T(), k=6), dict(d0=a1_offer.tree(n0=["add", "n1", "n2"], n1=a1_offer.READ, n2=["literal", "k"])),
        grant=dict(W=9, C=0), handles=dict(h="e"), profile="a2-pair"))


def single():
    """The one-tuple of the empty tuple has the slot of none, so only its kind tells the two contents apart."""
    return Own("a one-tuple", a1_offer.start(dict(o=4), dict(d0=a1_offer.tree(n0=a1_offer.T("n1"), n1=a1_offer.T())), grant=dict(W=9, C=9), profile="a2-pair"))


# No program of this edition forms a case, so a look from inside asks for none under other tags.
HOLD = "    if (!hold_constant(r,b,none)) return false;\n"
TAGS = HOLD + """    for (size_t t=1;t<4;++t) {
        b->tag.choice=t&1; b->tag.number=t>>1;
        if (find_content(r,b,slots_hash(b))) return fail(r,"a case under another tag");
    }
    b->tag.choice=b->tag.number=0;
    if (!find_content(r,b,slots_hash(b))) return fail(r,"none is not found");
"""
MIX = "    h=mixed(mixed(mixed(h,b->kind),b->tag.choice),b->tag.number);\n"
KIND, TAG = "c->kind!=b->kind || ", "c->tag.choice!=b->tag.choice || c->tag.number!=b->tag.number"
FLAT = (MIX, "")  # the hash says nothing about kind and tag, so only the comparison is left

# By hand: one hold for each of the entries e and k and of none, and one for the slot of none, which is e. No fourth block.
OWN_LIVE = dict(pool_acquired=4, pool_released_at_close=4, blocks_allocated=3, blocks_freed=3, held_before_close=0, held_by_walk=0, evidence="ok")
OWN_ACCESS = [["construction-header", ["builtin", "none"], None], ["construction-slot", ["builtin", "none"], "e"], ["construction-header", "e", None]]


KEY = "    content *k=reserve_content(r,b,slots_hash(b));\n    if (!k) { discard(r,b);"
ENTRY = "    k->id=b->id;\n    install_content(r,k);\n    b->state=LIVE;"


def twins():
    own, left = [], pick("addLeft", "production", table=ROWS)
    pool, _, blocks = left.triples()[0]
    # Without the two constants: the pool's own holds, less those of the empty tuple, of none and of its slot.
    for name, old, new, p, b in (
            ("no storage for the empty tuple", "        e=allocate_block(0);\n", "        e=NULL;\n", 3, 2),
            ("no storage for its key", KEY, KEY.replace("reserve_content(r,b,slots_hash(b))", "NULL"), 3, 1),
            ("no storage for the key of none", KEY, KEY.replace("reserve", "b->kind==A1_CASE?NULL:reserve"), 2, 0),
            ("no storage for none", "    block *b=allocate_block(1);\n", "    block *b=NULL;\n", 2, 1)):
        own.append((name, [(old, new)], left, 3, GUARD, balanced(pool - p, 0, blocks - b), b""))
    calls = "    if (!strcmp(r->o->profile,\"a2-pair\") && !install_constants(r)) return false;\n"
    own += [
        ("a profile without none", [(calls, "    (void)install_constants;\n")], left, 2, "m1 child: a wrong kind in a profile without none\n", None, None),
        ("the wrong kind takes the empty tuple", [("    e->box=r->none;\n", "    e->box=r->none->slot[0];\n")], left, 0, "", None, None),
        ("the empty tuple outside the index", [(ENTRY, ENTRY.replace("install_content(r,k)", "free(k)"))],
         pick("ZEmptyMiss", "production", table=ROWS), 0, "", None, None),
    ]
    own.append(("the pool's own empty tuple", [], pools(), 0, "", OWN_LIVE, None))
    taken = "    e->box=r->none;\n"
    before = b"".join(left.records[:next(i for i, r in enumerate(left.records) if b"admitted-none" in r)])
    own += [("none is dead", [(taken, taken + "    r->none->state=DYING;\n")], left, 2, None, None, before),
            ("no room in the count of none", [(taken, taken + "    r->none->refs=SIZE_MAX;\n")], left, 2, "m1 child: retain overflow\n", None, before)]
    one = single()
    own += [
        ("a case and a tuple with the same slot", [], one, 0, "", None, None),
        ("the same, and only the comparison tells", [FLAT], one, 0, "", None, None),
        ("the same, without the kind", [FLAT, (KIND, "")], one, 0, "", None, None),
        ("two tags with the same slot", [(HOLD, TAGS)], left, 0, "", balanced(*left.triples()[-1]), left.stream),
        ("the same, and only the comparison tells the tags", [(HOLD, TAGS), FLAT], left, 0, "", balanced(*left.triples()[-1]), left.stream),
        ("the same, and only the hash tells the tags", [(HOLD, TAGS), (TAG, "false")], left, 0, "", balanced(*left.triples()[-1]), left.stream),
        ("the same, without the tag", [(HOLD, TAGS), FLAT, (TAG, "false")], left, 2, "m1 child: a case under another tag\n", None, b""),
    ]
    own += [third(pick(c, "production", table=ROWS)) for c in ("addLeft", "Pair-add-TT", "SubTuple", "ZTI02W")]
    own += [third(pick(c, "production")) for c in ("MIX4", "B4-G05")]  # the other table: the construction is short too, or it is not
    return own


def paid(row, event):
    """The numbers of the commits of this operation."""
    return [i for i, r in enumerate(row.records) if json.loads(r).get("event") == event and json.loads(r)["phase"] == "Commit"]


FOUND = "    e->route=IN_RANGE;\n    e->box=x->slot[e->index];\n"
STOP = "    e->state=HOST; return true;\n"
CHILD = "            if (e.box->state!=PRIVATE && !live(e.box)) {\n"


def selections():
    """The twins of get and length, as twins() gives them. A twin of FAULTY must not print the frozen stream."""
    row = lambda c: pick(c, "production", table=ROWS)
    field, fresh, left, own = row("B11-G03"), row("Dead"), row("addLeft"), []
    at, made, wrong = paid(field, "get")[0], paid(fresh, "length")[0], paid(left, "add")[0]

    def upto(r, event, more=0):
        p, o, b = r.triples()[event]
        return balanced(p, o, b + more)

    # A stop after the hold: the frozen events before it, then the line of the stop. It says nothing about the position.
    for name, edits, r, event, more in (
            ("a get stops after its slot was read", [(FOUND, FOUND + STOP)], field, at, 0),
            ("a wrong kind stops after its hold", [("    e->box=r->none;\n", "    e->box=r->none;\n" + STOP)], left, wrong, 0),
            ("no storage for the block of a length", [("    block *b=e->box=allocate_block(0);\n    if (!b || !a1_reserve(&b->n,width)) { e->state=HOST; return true; }\n    b->width",
                                                       "    block *b=e->box=NULL;\n    if (!b || !a1_reserve(&b->n,width)) { e->state=HOST; return true; }\n    b->width")], fresh, made, 0),
            ("no storage for the digits of a length", [("{ e->state=HOST; return true; }\n    b->width=width;", "{ e->state=HOST; return true; }\n    e->state=HOST; return true;")], fresh, made, 1),
            ("no storage for the key of a length", [("    if (found) { e->hit=true; b->id=found->id; return true; }\n    key *k=*reservation=make_key(&b->n,(name){0});\n",
                                                     "    if (found) { e->hit=true; b->id=found->id; return true; }\n    key *k=*reservation=NULL;\n")], fresh, made, 1)):
        own.append((name, edits, r, 3, GUARD, upto(r, event, more), a1_form.stopped(r, event)))
    before = b"".join(field.records[:at])
    own += [("the field is dead", [(FOUND, FOUND + "    e->box->state=DYING;\n")], field, 2, None, None, before),
            ("no room in the field's count", [(FOUND, FOUND + "    e->box->refs=SIZE_MAX;\n")], field, 2, "m1 child: retain overflow\n", None, before)]
    own += [(name, [edit], row(c), 0, "", None, None) for name, edit, c in FAULTY]
    wide = Own("an index of 65 bits", a1_offer.start(dict(t=a1_offer.T("a", "b", "c"), a=5, b=6, c=7, k=2**64), dict(
        d0=a1_offer.tree(n0=["get", "n1", "n2"], n1=a1_offer.READ, n2=["literal", "k"])), grant=dict(W=99, C=0), handles=dict(h="t"), profile="a2-pair"))
    clean = dict(held_before_close=0, held_by_walk=0, evidence="ok")
    own += [("an index of 65 bits", [], wide, 0, "", clean, None), ("an index of 65 bits, cut to 64", [FAULTY[0][1]], wide, 0, "", clean, None)]
    rooted = Own("a one-tuple in the pool", a1_offer.start(dict(e=a1_offer.T(), o=a1_offer.T("e")), dict(d0=a1_offer.tree(n0=a1_offer.T("n1"), n1=a1_offer.T())),
                                                           grant=dict(W=9, C=9), handles=dict(h="o"), profile="a2-pair"))
    own += [("a one-tuple that the pool has beside none", [], rooted, 0, "", clean, None),
            ("a one-tuple that the pool has beside none, without the kind", [FLAT, (KIND, "")], rooted, 0, "", clean, None)]
    own += [third(row(c)) for c in ("B11-G01", "Rget", "Rlength", "B11-G30", "B11-G34", "RW", "RC", "GetSameName")]
    return own


# A fault, the smallest edit that makes it, and a frozen row that notices it. In each the result stays right, and only the record is wrong.
FAULTY = [
    ("an index is cut to 64 bits before its width is known", ("x->arity && y->width<=bits(x->arity);", "x->arity;"), "B11-G05"),
    ("an index is read for an empty tuple", ("e->read=x->arity && ", "e->read="), "PGA22"),
    ("the length of an empty tuple is found as a new natural", ("    if (found) { e->hit=true; b->id=found->id; return true; }\n    key *k=*reservation",
                                                                 "    if (found && 0) { e->hit=true; b->id=found->id; return true; }\n    key *k=*reservation"), "B11-G30"),
    ("a selection says that its kind was wrong", ("    e->route=OUT_OF_RANGE;\n", ""), "B11-G02"),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, help="new folder for the builds and report.json, outside the repository")
    out = parser.parse_args().folder
    out.mkdir()
    checked, bad = refusals()
    rows, own = chosen(), twins() + selections()

    def finish(results):
        """The twins without a fixed output: only what the page says about each is read here."""
        def last(name):
            return json.loads(a1_offer.split(results["twin " + name][1])[-1])["projection"].get("result")
        for name, want in (("the wrong kind takes the empty tuple", "\u27e8\u27e9"), ("the pool's own empty tuple", "option.0(\u27e8\u27e9)")):
            if last(name) != want:
                results["twin " + name][0]["differ"]["result"] = [want, last(name)]
        end = json.loads(a1_offer.split(results["twin " + name][1])[-1])
        seen = [[x["access"], x["reference"], x.get("obtained_reference")] for x in end["private_projection_accesses"]]
        if seen != OWN_ACCESS:
            results["twin " + name][0]["differ"]["accesses"] = [OWN_ACCESS, seen]
        for name, want in (("a case and a tuple with the same slot", "\u27e8\u27e8\u27e9\u27e9"), ("the same, and only the comparison tells", "\u27e8\u27e8\u27e9\u27e9")):
            paid = json.loads(a1_offer.split(results["twin " + name][1])[-2])["fragments"][-1]["publication"]
            seen = [last(name), paid["reference"], paid["interned"], paid["slots"]]
            if seen != [want, ["formed", 1], False, [["builtin", "empty-tuple"]]]:
                results["twin " + name][0]["differ"]["publication"] = seen
        for name, _, control in FAULTY:
            stream = pick(control, "production", table=ROWS).stream
            right, got = (json.loads(a1_offer.split(x)[-1])["projection"].get("result") for x in (stream, results["twin " + name][1]))
            if results["twin " + name][1] == stream or right != got:
                results["twin " + name][0]["differ"]["fault"] = ["not seen as expected", right, got]
        for name, want in (("an index of 65 bits", "option.0(⟨⟩)"), ("an index of 65 bits, cut to 64", 5)):
            if last(name) != want:
                results["twin " + name][0]["differ"]["result"] = [want, last(name)]
        for name, want in (("a one-tuple that the pool has beside none", "o"), ("a one-tuple that the pool has beside none, without the kind", ["builtin", "none"])):
            made = json.loads(a1_offer.split(results["twin " + name][1])[-2])["fragments"][-1]["publication"]
            seen = [last(name), made["reference"], made["interned"], made["slots"]]
            if seen != ["⟨⟨⟩⟩", want, True, ["e"]]:
                results["twin " + name][0]["differ"]["publication"] = seen
        # GN1: none out of a slot and none for an index out of range. The results are equal, and only the trace tells them apart.
        pair = [results["%s, production, ordinary" % c] for c in ("B11-G01", "B11-G02")]
        ends = [json.loads(a1_offer.split(text)[-1])["projection"]["result"] for _, text in pair]
        routes = [[f["route"] for r in map(json.loads, a1_offer.split(text)) if r.get("event") == "get" for f in r["fragments"] if f["phase"] == "Stage"] for _, text in pair]
        if ends != ["option.0(\u27e8\u27e9)"] * 2 or routes != [["in-range"], ["out-of-range"]]:
            pair[0][0]["differ"]["GN1"] = [ends, routes]
        name = "the same, without the kind"
        paid = json.loads(a1_offer.split(results["twin " + name][1])[-2])["fragments"][-1]["publication"]
        if (paid["reference"], paid["interned"]) != (["builtin", "none"], True):
            results["twin " + name][0]["differ"]["publication"] = paid
        name = "the empty tuple outside the index"
        if b'"builtin","empty-tuple"' not in pick("ZEmptyMiss", "production", table=ROWS).stream or results["twin " + name][1] == pick("ZEmptyMiss", "production", table=ROWS).stream:
            results["twin " + name][0]["differ"]["stream"] = "the index is not used"

    return a1_form.perform(out, [job(r) for r in rows], own, finish, dict(refused_rows_checked=checked, refusals_wrong=bad), bad)


if __name__ == "__main__":
    sys.exit(main())
