"""Are the documents able to notice a fault? Each row undoes one check of the runtime (rig's `edits`), then the documents of the kinds
aimed at run again. A plant is noticed if a document that agreed before now differs.  python3 planted.py RESULTS.jsonl"""
import json, sys
import campaign1 as C, rig
RT, CH = "m1_runtime.c", "child.c"
SEVEN = "the seven of ab2a488: "
PLANTS = [
    (SEVEN + "literal without an entry", RT, "if (i==o->pool_count) return M1_INVALID;", "", ["literal names no pool entry", "literal names no pool entry, in a definition that nothing calls", "pool entry of a literal missing", "empty pool"]),
    (SEVEN + "handle without an entry", RT, "if (!found) return M1_INVALID;", "", ["other handle names no pool entry"]),
    (SEVEN + "export", RT, 'strcmp(o->export_name,"b") || ', "", ["other export"]),
    (SEVEN + "scope", RT, 'strcmp(o->scope,"serial-root") ||', "", ["other scope"]),
    (SEVEN + "profile that needs a reading", RT, 'if (!strcmp(o->profile,"b13-pair") || !strcmp(o->profile,"a1-add-pair")) return false;', "", ["reading, statement and fixture_key missing", "the same three missing, no sum or difference in the program"]),
    (SEVEN + "sum or difference without a reading", RT, "if (im->nodes[i].op==ADD || im->nodes[i].op==SUB) return false;", "(void)im;", ["sum without a reading", "difference without a reading"]),
    (SEVEN + "stop at a sum without a row", RT, '(im->nodes[i].op!=ADD || !strcmp(o->profile,"a1-add-pair")) &&', "", ["scheduled stop at a sum without a row"]),
    ("offered handle names no entry", RT, "if (input && !r->input) return M1_INVALID;", "", ["offered handle names no pool entry"]),
    ("two labels of one number", RT, "if (lookup(r,&value)) { m1_nat_clear(&value); return M1_INVALID; }", "", ["two labels of one number"]),
    ("schedule of visit zero", RT, '!o->reading || strcmp(o->stop_after,"before-quote") || !strcmp(o->stop_visit,"0")) return false;', '!o->reading || strcmp(o->stop_after,"before-quote")) return false;', ["schedule of visit zero"]),
    ("schedule's after", RT, '!o->reading || strcmp(o->stop_after,"before-quote") || !strcmp(o->stop_visit,"0")) return false;', '!o->reading || !strcmp(o->stop_visit,"0")) return false;', ["schedule with a bad after"]),
    ("schedule of a let", RT, "if (im->nodes[i].op!=LET && (im", "if ((im", ["schedule of a let"]),
    ("selection of visit zero", RT, '++grounds; cause="visit-zero";', "", ["selection of visit zero"]),
    ("selection of a let", RT, "known=true; structural=STRUCTURAL(s->op);", "known=true;", ["selection of a let"]),
    ("leading zero", CH, "if (zero && digit(peek(w))) return NULL;", "(void)zero;", ["numeral with a leading zero", "leading zero in the visit of the selection"]),
    ("control byte in a string", CH, "if (c < 0x20) return NULL;", "if (c == EOF) return NULL;", ["control byte in a string"]),
    ("bad UTF-8", CH, "(c >= 0x80 && !utf8_tail(w, (unsigned)c, &scalar)) return NULL;", None, ["bad UTF-8"]),
    ("a member twice", CH, "(seen & (1u << i)) ||", "", ["member twice", "part of the grant twice", "member of the document twice"]),
    ("a handle or label twice", CH, "if (!strcmp(key, previous)) return false;", "(void)previous;", ["member twice"]),
    ("one code for both answers", CH, "&& strcmp(w->offer.accept,w->offer.reject)!=0", "", ["one code for both answers"]),
    ("bytes after the document", CH, "(blanks(w),w->next!=w->end) ||", "", ["bytes after the document"]),
    ("unknown reading", CH, ' || (w->offer.reading && strcmp(w->offer.reading,"metered"))', "", ["other reading"]),
]


def one(row):
    name, unit, old, new, kinds = row
    if new is None:
        old, new = "else if (c >= 0x80 && !utf8_tail(w, (unsigned)c, &scalar)) return NULL;", "else if (c >= 0x80) { *w->text++ = (unsigned char)c; continue; }"
    before = [r for r in map(json.loads, open(sys.argv[1])) if r["kind"] in kinds and not r["faults"]]
    now = [C.one((r["kind"], r["healthy"], r["turn"], ("production",)), [(unit, old, new)]) for r in before]
    hit = [r for r in now if r["faults"]]
    return "%s | %s | %d of %d documents notice it | %s" % ("noticed" if hit else "NOT NOTICED", name, len(hit), len(now), "; ".join(kinds))


if __name__ == "__main__":
    with rig.pool(2) as p:
        for line in p.map(one, PLANTS):
            print(line, flush=True)
