"""The seven operations of a4-pair in compiled programs, against the evaluator's streams.
python -B a4_compared.py NEW_FOLDER [--starts | --twins] [--only TEXT] [--part K/N]     hold the build and run slots and the memory cap

The form is that of a1_compared.py, and a1_analysis.py runs it. a4_compared.json has the starts with the SHA-256 of the evaluator's stream for each observer:
every row of the seven with its endings (paid, one unit of work or of construction short, the three stops), the ends of a certified stop, the corrected digits
of a quotient, the standing zero, and programs that go on with the parts of a division.
The twins are images whose C text has a fault of logic. None touches room or owners. Each must give another stream."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine"), str(HERE.parent)]
import a1_analysis
import a1_form
from a1_case import OTHER, slots

ROWS = json.loads((HERE / "a4_compared.json").read_text(encoding="utf-8"))
TABLE = dict(own=ROWS, replay={}, files={})
EVENT, NAT = "a4_event.h", "m1_admission.c"
ZERO = ["canonical", "natural-zero"]


def formations(record):
    """The names that a paid event gives, in their order. A division by a positive number forms three values, any other formation one."""
    if record["kind"] != "private-event" or record["phase"] != "Commit":
        return []
    shown = record["fragments"][-1]["publication"]
    names = [n["reference"] for n in shown.get("natural_stages", ())] + [shown.get("reference")]
    return names if names[-1] and names[-1][0] == "formed" and record["event"] not in ("local", "literal", "entry", "call", "get") else []


def misnamed(text):
    given = 0
    for at, line in enumerate(text.splitlines()):
        for name in formations(json.loads(line)):
            given += 1
            if name != ["formed", given]:
                return "line %d: formation %d has the name %s" % (at, given, name)
    return None


def counts(start, records):
    """The live record of a run that gave everything back (as in a1_case.py). A division's parts are blocks of their own, and its pair owns two
    values. A program that divides has a zero from the pool's side, the pool's own or one that is made."""
    records, pool, reached = list(records), start["pool"], set()
    sites = [s for f in start["program"]["definitions"].values() for s in f["sites"].values()]
    waiting = [start["admissions"][start["offered"][0]], *start["builtin_pool"], *(s[1] for s in sites if s[0] == "literal")]
    while waiting:
        label = waiting.pop()
        if label not in reached:
            reached.add(label)
            waiting += slots(pool[label])
    held = [pool[k] for k in reached]
    none = any(type(v) is list and v[:4] == ["case", "option", 2, 0] and pool[v[4]] == ["tuple", []] for v in held)
    more = (["tuple", []] not in held) + (not none) + (any(s[:2] == ["prim", "divmod"] for s in sites) and not any(v == ["natural", 1, "0"] or type(v) is int and not v for v in held))
    owners = made = 0
    for r in records:
        if r["kind"] == "private-event" and r["phase"] == "Commit":
            fresh = formations(r)
            shown = r["fragments"][-1]["publication"]
            owners += (r["event"] != "call") + (len(shown.get("slots", ())) if fresh else 0)
            made += len(fresh)
        elif r.get("transition") == "analysis-select":
            owners += r["selection"]["kind"] != "else"
    return a1_form.balanced(len(reached) + more + sum(len(slots(v)) for v in held) + (not none), owners, len(reached) + more + made)


a1_analysis.counts, a1_form.misnamed = counts, misnamed
# name, edits, start, the first line that differs, exit, stderr, what is printed, what the live record must say (as in a1_rules.py)
TWINS = [
    ("the adding back takes the divisor unmoved", [(NAT, 'carry+=(uint64_t)s[i]+moved(y,i,k);',
      'carry+=(uint64_t)s[i]+word(y,i);')],
     'divmod-558-760', ('divmod', 0), 0, '', OTHER, {}),
    ("a column's sum loses what is beyond 64 digits", [(NAT, 'low=low>>32|high<<32;',
      'low=low>>32;')],
     'mul-615-615', ('mul', 0), 0, '', OTHER, {}),
    ("the size pass of `and` starts at each operand's own top", [(NAT, 'if (own>top) own=top;',
      '')],
     'and-7-2', ('and', 0), 0, '', OTHER, {}),
    ("the greatest amount of a near right shift is one too large", [(NAT, 'b==1 ? 1 : 2*fewest-1;',
      'b==1 ? 1 : 2*fewest;')],
     'border-shr-45-3-40-0', ('shr', 0), 0, '', OTHER, {}),
    ("the divisor stands in the place of the standing zero", [(EVENT, 'e->part[0]?e->part[0]:r->standing;',
      'e->part[0]?e->part[0]:(block *)(uintptr_t)e->y;')],
     'other-zero-9', ('divmod', 0), 0, '', OTHER, {}),
    ("a shifted zero is not known by its mark", [(EVENT, 'op==A4_SHL && m1_nat_zero(&x->n)',
      'false')],
     'shl-0-6', ('shl', 0), 0, '', OTHER, {}),
    ("the upper end of a certified set without its minus 1", [(EVENT, 'over(r,q->b,q->a,1)',
      'over(r,q->b,q->a,0)')],
     'border-1-5-32-14', ('shl', 0), 0, '', OTHER, {}),
    ("the zero mark is told by the dividend's width", [(EVENT, 'S(y==1?"zero-mark"',
      'S(x==1?"zero-mark"')],
     'divmod-45-0', ('divmod', 0), 0, '', OTHER, {}),
    ("a right shift says that its result is made of bits", [(EVENT, 'p->op==SHL || p->op==SHR?"constructed-shift"',
      'p->op==SHL?"constructed-shift"')],
     'shr-1-0', ('shr', 0), 0, '', OTHER, {}),
    ("a shifted zero pays for the digits of the amount", [(NAT, 'gamma=1; c=1; break; }',
      'gamma=b; c=1; break; }')],
     'shl-0-6', ('shl', 0), 0, '', OTHER, {}),
    ("p of a left shift from R+1", [(NAT, 'p=width(2*(R+2)); T=4*p; gamma=b+R;',
      'p=width(2*(R+1)); T=4*p; gamma=b+R;')],
     'shl-1-1', ('shl', 0), 0, '', OTHER, {}),
    ("the range of the divisor begins at digit 1", [(NAT, 'a4_reads(ctx,2,0,b-1,A4_DIVISOR);',
      'a4_reads(ctx,2,b>1,b-1,A4_DIVISOR);')],
     'divmod-45-6', ('divmod', 0), 0, '', OTHER, {}),
    ("the count of a division has a sweep too many", [(NAT, "gamma=B+K*(B+1)+b+R;",
      "gamma=2*B+K*(B+1)+b+R;")],
     'divmod-45-6', ('divmod', 0), 0, '', OTHER, {}),
    ("a word that was kept is written as another", [(NAT, 'z->limbs[i]=kept[i];',
      'z->limbs[i]=kept[i?i-1:0];')],
     'mul-615-615', ('mul', 0), 0, '', OTHER, {}),
    ("the emission of a division shows the ranges of the size pass", [(EVENT, 'digit_ranges(l,e,1); P(",");',
      'digit_ranges(l,e,0); P(",");')],
     'divmod-45-6', ('divmod', 0), 0, '', OTHER, {}),
]

if __name__ == "__main__":
    sys.exit(a1_analysis.main(TABLE, TWINS, __doc__, lambda build, out: []))
