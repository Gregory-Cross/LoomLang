"""Definitions by rules (S3 B03 to B06, B09, B13) under a3b-pair, where one head of each has variables only, against streams made before the code.
python -B a1_rules.py NEW_FOLDER [--starts | --twins] [--only TEXT] [--part K/N]     hold the build and run slots and the memory cap

a1_rules.json has the starts with the SHA-256 of the stream for each observer, and the frames and jumps that the edition gives. `whole` has the edition's
stream where an image stops earlier, because the run needs a 65th frame. Where 1,000 rules differ in one number alone, only the first and the last stand
there, with `rules`.
The twins are images whose program or runtime has an edited text, as in a1_analysis.py. Then come the limit of a line's bytes, images that count their
frames, texts of the compiler with the search in a wrong place, and the comparer's order of the lines."""
import copy
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine"), str(HERE.parent)]
import a1_analysis
import a1_case
import a1_emit
import a1_jumps
import a1_offer
from a1_analysis import FAILED, FAULT, PROGRAM, PROJECTION, SENT, WATCHED
from a1_case import HEAD, NOTHING, OTHER, RECORDS, RUNTIME, SAME, STORAGE, TRANSPORT, lines, place
from a1_jumps import gone, step

ROWS = json.loads((HERE / "a1_rules.json").read_bytes())
RULES, MATCH = "a1_rules.h", "rule-selection"


def grown(d, n):
    """f with n rules. Those between the first and the last are the first one again, each with its place as the number in its head."""
    d = copy.deepcopy(d)
    f = d["program"]["definitions"]["f"]
    first, last = f["rules"]
    f["rules"] = [json.loads(json.dumps(first).replace('"n0"', '"n%d"' % j).replace('"m", 0', '"m", %d' % j)) for j in range(n - 1)] + [last]
    f["sites"].update(("n%d" % j, ["local", "f.r%d.x" % j]) for j in range(1, n - 1))
    return d


STARTS = {}
for row in ROWS:  # a start that ends another one earlier names that one and its own grant
    d = dict(STARTS[row["of"]], grant=row["grant"], start=row["name"]) if "of" in row else row["start"]
    STARTS[row["name"]] = grown(d, row["rules"]) if "rules" in row else d
TABLE = dict(own=[dict(name=r["name"], start=STARTS[r["name"]], streams=r["streams"], **{k: r[k] for k in ("says",) if k in r}) for r in ROWS], replay={}, files={})


def unstored(kind, after=0):
    return (RULES, WATCHED, WATCHED + "    static size_t left=%d;\n    if (kind==%d && !left--) l->failed=true;\n" % (after, kind))


def unsent(kind):
    return (RULES, SENT, "    if (kind==%d) { P(\"\\n\"); ++r->published; r->transport_stop=true; free(l->data); return false; }\n" % kind + SENT)


SEND, HELD = "    if (!a1_matched(r,f,i,k)) return -1;\n", "        ++b->refs; live_acquire();\n"
ASKED = "        if (b->tag.choice!=asked->choice || b->tag.number!=asked->number) return OTHER_TAG;\n"
EMPTY = "    return (*at)->kind==A1_TUPLE && !(*at)->arity?FITS:NOT_EMPTY;\n"
ROOM, FULL, FREE = "        if (b->refs>SIZE_MAX-wanted) {", "        if (f->cells[head[j].cell].box) {", "        if (at==im->capacity) {"
LOOK, NONE_FITS = "    for (;k<s->alternative;++k,head+=n) {\n", "    if (k==s->alternative) {"
PLACES = "        for (j=0;j<n;++j) {\n            b=f->cells[j].box;\n            fit found"
# If the line isn't sent: is the first variable's cell still empty?
EMPTYCELL = "    if (!a1_matched(r,f,i,k)) { fprintf(stderr,\"%d\\n\",!f->cells[n].box); return -1; }\n"
AFTER = "(e.state!=WORK || s->op!=CALL || !ruled(r,s->callee) || a1_unreached(r,f,i))"
STOPPED = "    if (a1_transport(r,send) && e.state!=PAID && %s) a1_cut(r,f,send);\n" % AFTER
PAYER = "    t->payer=t->activation;\n#endif\n    t->holder=dest;\n"
JUMPED = "#ifdef LOOM_A3\n        t->payer=t->activation;\n#endif\n        t->activation=r->activation;\n"
# In jump-rule the search is site 13. Rule 0 has the cells 2 and 3 for its variables and jumps from site 10.
FIND = "b=a1_match(r,&f,13); if(b<0) goto stop;\n"
OVER = gone(4, 3, 2, 1, 0) + step(10, "jump")
SHAPE = lambda old, new, *more: ([(PROGRAM, old, new), *more], "jump-rule", ("entry", 0), 2, FAULT("Admission shape"), NOTHING, None)
FIRST, SECOND, THIRD, END = (MATCH, 0), (MATCH, 1), (MATCH, 2), (PROJECTION, 0)

# name, edits, start, the line it is about, exit, stderr, what is printed, what the live record must say (None: an exit that is not 0, or an account that does not close)
TWINS = [
    # A line that can't be stored or sent
    ("no storage for the line of a search", [unstored(16), (RULES, SEND, EMPTYCELL)], "jump-rule", FIRST, 3, "1\n" + STORAGE, HEAD, {}),
    ("the same after a jump", [unstored(16, 1), (RULES, SEND, EMPTYCELL)], "jump-rule", SECOND, 3, "1\n" + STORAGE, HEAD, {}),
    ("the same in two open subjects", [unstored(16)], "open-two-subjects", FIRST, 3, STORAGE, HEAD, {}),
    ("the owners come before the line", [unstored(16), (RULES, SEND, ""), (RULES, "    return (int)k;\n", EMPTYCELL + "    return (int)k;\n")], "jump-rule", FIRST, 3, "0\n" + STORAGE, HEAD, {}),
    ("the line of a search isn't sent", [unsent(16)], "jump-rule", FIRST, 3, TRANSPORT, HEAD, FAILED),
    ("no storage for the line after a stop", [unstored(17)], "cut-open-two-subjects-W4", FIRST, 3, STORAGE, HEAD, {}),
    ("the line after a stop isn't sent", [unsent(17)], "cut-open-two-subjects-W4", FIRST, 3, TRANSPORT, HEAD, FAILED),
    # What a head looks at
    ("the search begins at the second rule", [(RULES, LOOK, LOOK.replace("(;", "(k=1,head+=n;"))], "later-rules-never", FIRST, 0, "", OTHER, {}),
    ("after a jump the search goes on from the rule chosen last", [(RULES, LOOK, "    static size_t last;\n    if (jumped(f)) { k=last; head+=n*k; }\n" + LOOK),
                                                                   (RULES, NONE_FITS, "    last=k;\n" + NONE_FITS)], "jump-back-to-the-first", SECOND, 0, "", OTHER, {}),
    ("the kind of a block isn't looked at", [(RULES, "        if (b->kind!=A1_CASE) return NO_CASE;\n", "        if (b->kind!=A1_CASE && b->kind!=A1_TUPLE) return NO_CASE;\n")], "kind-tuple", FIRST, 0, "", OTHER, {}),
    ("the choice isn't looked at", [(RULES, ASKED, ASKED.replace("b->tag.choice!=asked->choice || ", ""))], "choices-by-name", FIRST, 0, "", OTHER, {}),
    ("the choice is looked at in the outer tag only", [(RULES, ASKED, ASKED.replace("b->tag.choice!=asked->choice || ", "(!*depth && b->tag.choice!=asked->choice) || "))],
     "payload-of-another-choice", FIRST, 0, "", OTHER, {}),
    ("the search leaves out the places after the tenth", [(RULES, PLACES, PLACES.replace("{\n", "{\n            if (j>9) continue;\n"))], "place-eleven", FIRST, 0, "", OTHER, {}),
    ("the number isn't looked at", [(RULES, ASKED, ASKED.replace(" || b->tag.number!=asked->number", ""))], "kind-b1", FIRST, 0, "", OTHER, {}),
    ("the number of a case is cut to 32 bits", [(RULES, ASKED, ASKED.replace("b->tag.number!=asked->number", "(uint32_t)b->tag.number!=(uint32_t)asked->number"))], "wide-numbers", FIRST, 0, "", OTHER, {}),
    ("only the outer tag is looked at", [(RULES, ASKED, ASKED.replace("if (", "if (!*depth && (").replace("number) ", "number)) "))], "nested-left-inner", FIRST, 0, "", OTHER, {}),
    ("any payload is the empty tuple", [(RULES, EMPTY, "    return FITS;\n")], "kind-a0-of-natural", FIRST, 0, "", OTHER, {}),
    ("any natural is the empty tuple", [(RULES, EMPTY, EMPTY.replace("(*at)->kind==A1_TUPLE && ", ""))], "kind-a0-of-natural", FIRST, 0, "", OTHER, {}),
    ("any tuple is the empty one", [(RULES, EMPTY, EMPTY.replace(" && !(*at)->arity", ""))], "kind-a0-of-tuple", FIRST, 0, "", OTHER, {}),
    ("a block on the way is dead", [(RULES, LOOK, "    f->cells[0].box->slot[0]->refs=0;\n" + LOOK)], "jump-rule", FIRST, 2, FAULT("dead block formed 1 in slot 0 of formed 2, match"), HEAD, None),
    # Owners
    ("a variable holds nothing", [(RULES, HELD, "        live_acquire();\n")], "one-block-twice", END, 2, None, HEAD, None),
    ("a variable holds twice", [(RULES, HELD, HELD.replace("++b->refs", "b->refs+=2"))], "one-block-twice", FIRST, 0, "", SAME, None),
    ("a variable's hold isn't in the live record", [(RULES, HELD, "        ++b->refs;\n")], "one-block-twice", FIRST, 0, "", SAME, None),
    ("two variables of one block hold once", [(RULES, HELD, "        if (!j || b!=f->cells[j-1].box) { ++b->refs; live_acquire(); }\n")], "one-block-twice", None, 2, None, SAME, None),
    ("a variable takes the argument's own hold", [(RULES, HELD, "        if (!head[j].depth) { im->tickets[f->cells[j].index].box=NULL; f->cells[j]=(cell){0}; } else { ++b->refs; live_acquire(); }\n")],
     "one-block-twice", ("local", 3), 2, FAULT("record binder"), HEAD, None),
    ("a variable is the whole argument", [(RULES, "        (void)a1_fits(r,head+j,j+1,&b,&depth,NULL);\n", "")], "block-inside", ("local", 3), 0, "", OTHER, {}),
    ("the variables come before the test of their cells", [(RULES, "    for (size_t left=wanted;left;++at) {", "    f->cells[n]=f->cells[0];\n    for (j=0;j<n;++j) if (f->cells[head[j].cell].box) { fail(r,\"late\"); return -1; }\n    for (size_t left=wanted;left;++at) {")],
     "one-block-twice", FIRST, 2, FAULT("late"), HEAD, None),
    # Tests before the line
    ("a variable's cell is full", [(RULES, LOOK, "    f->cells[n+1]=f->cells[0];\n" + LOOK)], "one-block-twice", FIRST, 2, FAULT("full destination f.r0.y"), HEAD, None),
    ("room for one holder and not for two", [(RULES, LOOK, "    f->cells[0].box->refs=SIZE_MAX-1;\n" + LOOK)], "one-block-twice", FIRST, 2, FAULT("retain overflow"), HEAD, None),
    ("room for two holders and no more", [(RULES, LOOK, "    f->cells[0].box->refs=SIZE_MAX-2;\n" + LOOK)], "one-block-twice", ("local", 3), 2, FAULT("retain overflow"), HEAD, None),
    ("no free ticket", [(RULES, FREE, "        if (f) {")], "one-block-twice", FIRST, 2, FAULT("ticket table"), HEAD, None),
    ("an argument forgets who paid it", [(RUNTIME, PAYER, PAYER.replace("t->activation", "0"))], "jump-rule", FIRST, 2, FAULT("argument 1 without its call"), HEAD, None),
    ("the same at a jump", [(RUNTIME, JUMPED, JUMPED.replace("t->payer=t->activation", "t->payer=0"))], "jump-rule", SECOND, 2, FAULT("argument 1 without its call"), HEAD, None),
    ("the definition itself has paid its argument", [(RUNTIME, PAYER, PAYER.replace("t->activation", "f->number"))], "jump-rule", FIRST, 0, "", OTHER, {}),
    ("the same at a jump: the activation after it", [(RUNTIME, JUMPED, JUMPED.replace("t->payer=t->activation", "t->payer=r->activation"))], "jump-rule", SECOND, 0, "", OTHER, {}),
    # The program's text
    ("a search twice", [(PROGRAM, FIND, FIND + FIND)], "jump-rule", ("local", 0), 2, FAULT("full destination f.cell.2"), HEAD, None),
    ("a search after the body", [(PROGRAM, step(12) + gone(3, 2), step(12) + gone(3, 2) + FIND)], "jump-rule", END, 2, FAULT("a search of rules away from its call"), HEAD, None),
    ("a jump goes past the search", [(PROGRAM, "body:\n" + FIND, FIND + "body:\n")], "jump-rule", SECOND, 2, FAULT("empty read source f.cell.3"), HEAD, None),
    ("a variable stays at the jump", [(PROGRAM, OVER, OVER.replace(gone(2), ""))], "jump-rule", SECOND, 2, FAULT("full destination f.cell.2"), HEAD, None),
    ("a variable goes twice", [(PROGRAM, OVER, OVER.replace(gone(3), gone(3, 3)))], "jump-rule", SECOND, 2, FAULT("empty f.cell.3"), HEAD, None),
    ("each body under the other's number", [(PROGRAM, "b=a1_match(r,&f,25);", "b=1-a1_match(r,&f,25);")], "same-names", ("local", 0), 0, "", OTHER, {}),
    ("no rule's body", [(PROGRAM, "b=a1_match(r,&f,25);", "b=2+a1_match(r,&f,25);")], "same-names", ("local", 0), 2, None, HEAD, None),
    # The image's tables
    ("a head asks for another number", [(PROGRAM, "tags_13[]={{3,1},", "tags_13[]={{3,0},")], "jump-rule", FIRST, 0, "", OTHER, {}),
    ("a number beyond the choice", *SHAPE("tags_13[]={{3,1},", "tags_13[]={{3,2},")),
    ("an unknown choice", *SHAPE("tags_13[]={{3,1},", "tags_13[]={{5,0},")),
    ("a variable in a parameter's cell", *SHAPE('{tags_13+0,1,2,"f.r0.x"}', '{tags_13+0,1,1,"f.r0.x"}')),
    ("two variables of a head in one cell", *SHAPE('{tags_13+1,0,3,"f.r0.t"}', '{tags_13+1,0,2,"f.r0.t"}')),
    ("no head of variables only", *SHAPE('{tags_13+1,0,2,"f.r1.x"}', '{tags_13+0,1,2,"f.r1.x"}')),
    ("a place that asks for nothing", *SHAPE('{tags_13+1,0,3,"f.r0.t"}', "{tags_13+1,0,0,NULL}")),
    ("an empty payload with a cell", *SHAPE('{tags_13+0,1,2,"f.r0.x"}', "{tags_13+0,1,2,NULL}")),
    ("one place more than the rules have", *SHAPE('{tags_13+1,0,0,NULL}}', '{tags_13+1,0,2,"f.r2.x"},{tags_13+1,0,0,NULL}}')),
    ("a place without tags", *SHAPE('{tags_13+1,0,3,"f.r0.t"}', '{NULL,0,3,"f.r0.t"}')),
    ("one rule fewer than bodies", *SHAPE(",2,2,NULL,heads_13}", ",2,1,NULL,heads_13}")),
    ("one parameter too many", *SHAPE(",2,2,NULL,heads_13}", ",3,2,NULL,heads_13}")),
    ("one parameter too few", *SHAPE(",2,2,NULL,heads_13}", ",1,2,NULL,heads_13}")),
    ("heads at a literal", *SHAPE('{"n3","d.n3","z",LITERAL,0,0,2,1,"d",NULL,0,0,1,NULL,NULL,0,0,0,NULL,NULL}', '{"n3","d.n3","z",LITERAL,0,0,2,1,"d",NULL,0,0,1,NULL,NULL,0,0,0,NULL,heads_13}')),
    ("the rules inside another site", *SHAPE('"f.rules.",NULL,RULES,0,0,0,0,', '"f.rules.",NULL,RULES,0,0,12,1,')),
    ("another site in the image's list", *SHAPE("ruled[]={13}", "ruled[]={12}")),
    ("a definition that isn't in the image's list", *SHAPE(",ruled,1}", ",ruled,0}")),
    ("the list has one too many", *SHAPE(",ruled,1}", ",ruled,2}", (PROGRAM, "ruled[]={13}", "ruled[]={13,13}"))),
    ("the list in another order", [(PROGRAM, "ruled[]={20,24,", "ruled[]={24,20,")], "coverage-order", ("entry", 0), 2, FAULT("Admission shape"), NOTHING, None),
    # What the lines say
    ("the first line forgets a definition", [(RECORDS, "for (size_t n=0;n<r->im->ruled_count;++n) { if (n) P(\",\");", "for (size_t n=1;n<r->im->ruled_count;++n) { if (n>1) P(\",\");")], "coverage-order", ("entry", 0), 0, "", OTHER, {}),
    ("a variable's depth is 0", [(RULES, 'P(",\\"payload_depth\\":"); N(p->depth);', 'P(",\\"payload_depth\\":"); N(0);')], "jump-rule", FIRST, 0, "", OTHER, {}),
    ("a read finds the rule by the cell", [(RULES, "s->heads+(in->position-1)*s->choice", "s->heads")], "origin-second", ("local", 0), 2, FAULT("record binder"), OTHER, None),
    ("no line after a stop at the call", [(RUNTIME, "a1_unreached(r,f,i))) a1_cut", "true)) a1_cut")], "cut-jump-rule-W15", THIRD, 0, "", OTHER, {}),
    ("the line after a stop at any call", [(RUNTIME, "!ruled(r,s->callee) || ", "(ruled(r,s->callee),false) || ")], "cut-plain-and-ruled-W4", END, 0, "", OTHER, {}),
    ("the line after a stop at the limit of frames", [(RUNTIME, "(e.state!=WORK || s->op", "(s->op")], "deep-63-2", END, 0, "", OTHER, {}),
    ("the line after the cuts", [(RUNTIME, STOPPED, "    if (a1_transport(r,send) && e.state!=PAID) { a1_cut(r,f,send); (void)%s; }\n" % AFTER)], "cut-open-two-subjects-W4", FIRST, 0, "", OTHER, {}),
    ("an argument after a stop has no payment of its own", [("a1_analysis.h", "    if (t->origin.site) supplied(l,r,f,t,pos); else completed(l,r,f,i,pos,false);\n", "    (void)t; completed(l,r,f,i,pos,false);\n")],
     "cut-origin-both-W3", ("call", 0), 0, "", OTHER, {}),
]


def limits(right):
    """Both lines are held to the bytes of a record. One byte less than it needs, and a line isn't sent."""
    for name, kind in (("jump-rule", 16), ("cut-jump-rule-W5", 17)):
        text = right[name]
        size = len(text.splitlines(keepends=True)[place(text, FIRST)].encode("utf-8"))
        for limit, code, err, output in ((size, 0, "", SAME), (size - 1, 3, FAULT("record bytes"), HEAD)):
            yield ("a line %s of %d bytes at a limit of %d" % (kind, size, limit), [(RULES, "    out.limit=A1_RECORD_BYTES;", "    static bool one; out.limit=A1_RECORD_BYTES;\n    if (kind==%d && !one) { one=true; out.limit=%d; }\n   " % (kind, limit))],
                   name, FIRST, code, err, output, {})


# Texts of the compiler for jump-rule with the search in a wrong place, for the check of an image's assembly.
BODY, BACK = "body:\n" + FIND, "goto body;\n"
WRONG = [
    ("no search", [(BODY, "body:\nb=(int)f.number&1;\n")]),
    ("the search of another site", [(BODY, BODY.replace("13", "12"))]),
    ("a jump past the search", [(BODY, BODY + "past:\n"), (step(10, "jump") + BACK, step(10, "jump") + "goto past;\n")]),
    ("a step before the search", [(BODY, "body:\n" + step(6) + FIND)]),
    ("a release before the search", [(BODY, "body:\n" + gone(3) + FIND)]),
    ("a search before the entry is closed", [("a1_close(r,&f);\n" + BODY, "body:\n" + FIND + "a1_close(r,&f);\n")]),
    ("a second search in a body", [(step(12), FIND + step(12))]),
    ("a search between the payment and the jump", [(step(10, "tail"), step(10, "tail") + FIND)]),
]


def order(right):
    """The comparer of long streams knows where a line of a search may stand, and where one must."""
    import a1_compare
    import stream_compare as S
    S.stop_record, S.envelopes, S.subject_cut, S.DEPTH, S.E3_PROFILES = a1_compare.stop_record, a1_compare.envelopes, a1_compare.subject_cut, a1_emit.DEPTH, a1_emit.E3_PROFILES
    context = lambda text, profile="a3b-pair": dict(batch=text["batch"], start=text["start"], context=dict(descriptors=dict(text["start_context"]["descriptors"], profile=profile)))

    def said(rows, d):
        end = S.Ending(d, "ordinary")
        wrong = next((x for x in map(end.take, rows) if x), None)
        return wrong or (None if end.complete else "no end")  # only now has `end` read the rows
    raw = {name: text.encode("utf-8").splitlines(keepends=True) for name, text in right.items()}
    for name, rows in raw.items():
        yield dict(case="comparer: " + name, differ={} if said(rows, context(json.loads(rows[0]))) is None else dict(seen=said(rows, context(json.loads(rows[0])))))
    whole, cut = raw["jump-rule"], raw["cut-open-two-subjects-W4"]
    a, c = place(right["jump-rule"], FIRST), place(right["cut-open-two-subjects-W4"], FIRST)
    mine, theirs = context(json.loads(whole[0])), context(json.loads(cut[0]))
    line = json.loads(whole[a])
    other = a1_emit.encode(dict(line, committed_prefix=line["committed_prefix"] + 1))
    for name, rows, d in (("a search before its call", [*whole[:a - 1], whole[a], whole[a - 1], *whole[a + 1:]], mine), ("two searches", [*whole[:a], whole[a], *whole[a:]], mine),
                          ("no search", [*whole[:a], *whole[a + 1:]], mine), ("a search with another prefix than its call's", [*whole[:a], other, *whole[a + 1:]], mine),
                          ("a search under a profile without rules", whole, context(json.loads(whole[0]), "a3a-pair")),
                          ("a search after a stop", [*cut[:c], whole[a], *cut[c + 1:]], theirs), ("the line after a stop comes after a cut", [*cut[:c], cut[c + 1], cut[c], *cut[c + 2:]], theirs),
                          ("two lines after a stop", [*cut[:c + 1], cut[c], *cut[c + 1:]], theirs), ("no line after a stop", [*cut[:c], *cut[c + 1:]], theirs),
                          ("the line of a stop after a paid call", [*whole[:a], cut[c], *whole[a + 1:]], mine)):
        reason = said(rows, d)
        yield dict(case="comparer, order: " + name, differ={} if reason not in (None, "no end") else dict(seen=reason), seen=reason)


def after(build, out):
    names = ("jump-rule", "cut-jump-rule-W5", "cut-open-two-subjects-W4", "same-names", "deep-63-2", "cut-origin-both-W3")
    right, bad = {}, []
    for name in names:
        code, text, err, _ = a1_offer.child(build("right " + name, STARTS[name], "development", []), a1_emit.prepare(a1_offer.raw(STARTS[name]), "ordinary")[1])
        right[name] = text
        bad += [] if (code, err) == (0, "") else [dict(case="right: " + name, differ=dict(seen=[code, err[-300:]]))]
    if bad:
        return bad
    report = [a1_analysis.judged(build, t, right[t[2]], STARTS[t[2]]) for t in limits(right)]
    # The control of the comparison of the objects: a comment plants nothing, and the runner has to say so.
    row = ("a comment", [(RULES, SEND, "/* nothing */" + SEND)], "jump-rule", FIRST, 0, "", SAME, {})
    healthy = build("right jump-rule", STARTS["jump-rule"], "development", [])
    seen = a1_analysis.judged(build, row, right["jump-rule"], STARTS["jump-rule"], healthy)["differ"]
    report.append(dict(case="a comment plants nothing", differ={} if set(seen) == {"edit"} else dict(seen=seen)))
    chosen = [r for r in ROWS if not ("whole" in r or "of" in r or "rules" in r) and r["streams"]["ordinary"] and r["start"]["batch"] == "R1"]
    report += a1_jumps.counted(build, [dict(r, start=STARTS[r["name"]]) for r in chosen], STARTS)
    report += a1_jumps.texts(out, STARTS, ("jump-rule", "loop-last-owner", "same-names", "one-block-twice", "loop-only-jumps", "plain-and-ruled"), WRONG, "jump-rule", "definition_1")
    return report + list(order(right))


if __name__ == "__main__":
    sys.exit(a1_analysis.main(TABLE, TWINS, __doc__, after))
