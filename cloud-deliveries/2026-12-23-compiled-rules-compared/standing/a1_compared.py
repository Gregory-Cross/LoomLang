"""Fifty programs with definitions by rules, drawn by someone who built neither the evaluator nor the compiler, against the evaluator's streams.
python -B a1_compared.py NEW_FOLDER [--starts | --twins] [--only TEXT] [--part K/N]     hold the build and run slots and the memory cap

The form is that of a1_rules.py, and a1_analysis.py runs it. a1_compared.json has the starts with the SHA-256 of the evaluator's stream for each observer,
and the frames and jumps that the program's text gives. The fifty were chosen from 4,200 so that they see each planted fault and have the rarest happenings.
The twins are images whose C text has a fault of logic: a wrong rule, a wrong name, a wrong order. Each must give another stream.
Its place is compiler/m2/development. Until then it finds that folder from cloud-deliveries/2026-12-23-compiled-rules-compared/standing."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
DEVELOPMENT = HERE if (HERE / "a1_analysis.py").exists() else HERE.parents[2] / "compiler/m2/development"
sys.path[:0] = [str(DEVELOPMENT), str(DEVELOPMENT.parent / "machine"), str(DEVELOPMENT.parent)]
import a1_analysis
import a1_jumps
from a1_case import OTHER

ROWS = json.loads((HERE / "a1_compared.json").read_text(encoding="utf-8"))
# Two more starts, right only with the repairs F1-arm-in-cell-0.patch and F2-largest-case-number.patch. Set this to True once they are in.
REPAIRED = False
if REPAIRED:
    ROWS += json.loads((HERE / "a1_compared_repaired.json").read_text(encoding="utf-8"))
STARTS = {r["name"]: r["start"] for r in ROWS}
TABLE = dict(own=[dict(name=r["name"], start=r["start"], streams=r["streams"]) for r in ROWS], replay={}, files={})

# name, edits, start, the first line that differs, exit, stderr, what is printed, what the live record must say (as in a1_rules.py)
TWINS = [
    ("a head that fits is passed over in every fifth activation", [("a1_rules.h", "        if (j==n) break;\n    }\n    if (k==s->alternative)",
      "        if (j==n && (k+1==s->alternative || f->number%5)) break;\n    }\n    if (k==s->alternative)")],
     "plain-7", ('rule-selection', 3), 0, "", OTHER, {}),
    ("the choice's name is asked at the inner tags only", [("a1_rules.h", "if (b->tag.choice!=asked->choice ||",
      "if ((*depth && b->tag.choice!=asked->choice) ||")],
     "miss-1766", ('rule-selection', 0), 0, "", OTHER, {}),
    ("a tuple of one field passes for the empty one", [("a1_rules.h", "return (*at)->kind==A1_TUPLE && !(*at)->arity?FITS:NOT_EMPTY;",
      "return (*at)->kind==A1_TUPLE && (*at)->arity<2?FITS:NOT_EMPTY;")],
     "none-835", ('rule-selection', 3), 0, "", OTHER, {}),
    ("a failure in argument 4 or later is told as in 3", [("a1_rules.h", "N(j+1); P(\",\\\"failure\\\":{\");",
      "N(j+1>3?3:j+1); P(\",\\\"failure\\\":{\");")],
     "again-1794", ('rule-selection', 0), 0, "", OTHER, {}),
    ("the last binding given up isn't told", [("a1_rules.h", "bindings(l,r,f,s,k,j); P(\"],\\\"failing_position",
      "bindings(l,r,f,s,k,j?j-1:0); P(\"],\\\"failing_position")],
     "miss-1766", ('rule-selection', 0), 0, "", OTHER, {}),
    ("the tag that was asked for is always the outer one", [("a1_rules.h", "whole_tag(l,r,head[j].tags[depth]); P(\",\\\"observed",
      "whole_tag(l,r,head[j].tags[0]); P(\",\\\"observed")],
     "middle-521", ('rule-selection', 0), 0, "", OTHER, {}),
    ("a failure at depth 3 is told as at depth 2", [("a1_rules.h", "P(\"\\\"payload_depth\\\":\"); N(depth); P(\",\\\"reason",
      "P(\"\\\"payload_depth\\\":\"); N(depth>2?2:depth); P(\",\\\"reason")],
     "plain-6", ('rule-selection', 0), 0, "", OTHER, {}),
    ("a variable at depth 3 gets the whole argument", [("a1_rules.h", "        while (im->tickets[at].box) ++at;\n        cell *to=",
      "        if (head[j].depth>2) b=f->cells[j].box;\n        while (im->tickets[at].box) ++at;\n        cell *to=")],
     "miss-206", ('local', 0), 0, "", OTHER, {}),
    ("a variable inside a bare none forgets its origin", [("a1_rules.h", "if (t->origin.site) { P(\",\\\"argument_origin",
      "if (t->origin.site && !p->depth) { P(\",\\\"argument_origin")],
     "wide-921", ('rule-selection', 1), 0, "", OTHER, {}),
    ("the variables of rule 3 and later are bound one Commit early", [("a1_rules.h", "P(\",\\\"bound_at_prefix\\\":\"); N(f->bound); P(\",\\\"parameter_position",
      "P(\",\\\"bound_at_prefix\\\":\"); N(f->bound-(k>2)); P(\",\\\"parameter_position")],
     "zero-1018", ('rule-selection', 0), 0, "", OTHER, {}),
    ("rule numbers begin again at 32", [("a1_rules.h", "    P(\",\\\"rule\\\":\"); N(k);\n    if",
      "    P(\",\\\"rule\\\":\"); N(k%32);\n    if")],
     "many-1701", ('rule-selection', 0), 0, "", OTHER, {}),
    ("no line that no rule was tried, if the call has two arguments", [("m1_runtime.c", "!ruled(r,s->callee) || a1_unreached",
      "s->arity==2 || !ruled(r,s->callee) || a1_unreached")],
     "again-258", ('rule-selection', 3), 0, "", OTHER, {}),
    ("an analysis takes alternative 0 of any choice", [("a1_analysis.h", "b->kind==A1_CASE && b->tag.choice==s->choice",
      "b->kind==A1_CASE && (b->tag.choice==s->choice || (!b->tag.number && s->alternative && !s->arms[0].number))")],
     "subjects-684", ('analysis-select', 0), 0, "", OTHER, {}),
    ("a shared operand counts its second visit as its first", [("m1_runtime.c", "    r->im->visits[i]=*v; /* so that",
      "    r->im->visits[i]=v==r->im->visits+i?*v:1; /* so that")],
     "plain-7", ('local', 3), 0, "", OTHER, {}),
    ("the numbers of wide cases are compared as doubles", [("a1_rules.h", "b->tag.number!=asked->number",
      "(double)b->tag.number!=(double)asked->number")],
     "edge-10006", ('rule-selection', 1), 0, "", OTHER, {}),
    ("a jump exchanges arguments 2 and 3 of three", [("m1_runtime.c", "cell *from=argument(r,f,s,j),*to=f->cells+j;",
      "cell *from=argument(r,f,s,j),*to=f->cells+(s->arity==3 && j?3-j:j);")],
     "plain-7", ('rule-selection', 1), 0, "", OTHER, {}),
    ("a variable is told under the name that rule 0 has in its place", [("a1_rules.h", "P(\",\\\"binder\\\":\"); S(p->name);",
      "P(\",\\\"binder\\\":\"); S(s->heads[j].name?s->heads[j].name:p->name);")],
     "zero-1018", ('rule-selection', 0), 0, "", OTHER, {}),
    ("open subjects are cut from the outside in", [("a1_analysis.h", "for (size_t n=r->open;n-- && subject_line(r,f,r->im->subjects+n,",
      "for (size_t n=r->open;n-- && subject_line(r,f,r->im->subjects+(r->open-1-n),")],
     "plain-1945", ('analysis-subject-cut', 0), 0, "", OTHER, {}),
    ("after a jump the first rule isn't tried", [("a1_rules.h", "    for (;k<s->alternative;++k,head+=n) {\n",
      "    if (f->number>1 && s->alternative>1 && r->called && im->nodes[r->called].callee && !strcmp(im->nodes[r->called].definition,s->definition)) { ++k; head+=n; }\n    for (;k<s->alternative;++k,head+=n) {\n")],
     "again-258", ('rule-selection', 1), 0, "", OTHER, {}),
]


def after(build, out):
    return list(a1_jumps.counted(build, ROWS, STARTS))


if __name__ == "__main__":
    sys.exit(a1_analysis.main(TABLE, TWINS, __doc__, after))
