"""Faults planted in the printed units of an image, one at a time. Is each noticed?   LOOM_STARTS=.. python3 -B plants.py
A fault is a wrong answer, price, range, name or order in text. None touches room, owners or indices. Each is tried on the stored starts, those of the
operations it names first, then on edges (edges.py) and drawn programs (campaign.py). It counts as seen at the first stream that differs from the evaluator's."""
import glob, json, os, sys
import rig, campaign, edges
EVENT, FUNCTIONS, RECORDS, RUNTIME = "a4_event.h", "m1_admission.c", "m1_records.c", "m1_runtime.c"
PLANTS = [
    ("the draft's price of and, or, xor", "and or xor", FUNCTIONS, "#define A4_BIT_STEPS(m,R) ((R)+1)", "#define A4_BIT_STEPS(m,R) (2*((m)+1))"),
    ("a sole width as an interval", "or xor and", FUNCTIONS, "lo=hi=m;\n        form=A4_PAIR;", "lo=hi=m;"),
    ("no size pass is said for a far shift", "shr", EVENT, "e->far=op==A4_SHR && y->width>bits(x->width);", "e->far=false;"),
    ("the certificate one width late", "certified shl", FUNCTIONS, "b-2>=grant", "b-2>grant"),
    ("the certificate from the whole grant", "certified shl", EVENT, "width_left(&r->work,r->spent.w)", "width_left(&r->work,0)"),
    ("a power held against C without what is spent", "shl", EVENT, "width_left(&r->construction,r->spent.c+a-minus)", "width_left(&r->construction,a-minus)"),
    ("a power held against C one digit off", "shl", EVENT, "r->spent.c+a-minus)<=power", "r->spent.c+a-minus)<power"),
    ("the upper end keeps C and not C+1", "shl", EVENT, "if (spent) { remaining(l,r,s,spent-1); return; }", "if (spent) { remaining(l,r,s,spent); return; }"),
    ("C+1 without its carry", "shl", EVENT, "while (t[i]=='9') t[i--]='0';", "if (t[i]=='9') t[i]='8';"),
    ("the point and an end 0 stay two pieces", "shl", EVENT, "if (image && !e->short_point && !e->short_lo) form=A4_INTERVAL;", ""),
    ("the construction checked before the work", "divmod-7-0 divmod-7-8", EVENT, "e->state=e->deficit.w?WORK:CONSTRUCTION; return true; }\n    } else", "e->state=e->deficit.c?CONSTRUCTION:WORK; return true; }\n    } else"),
    ("the ranges of the size pass at the Stage", "shl shr mul", EVENT, "e->emitting=1;", "e->emitting=0;"),
    ("the last digit of a range is its first", "add and", EVENT, "A4_COLUMN,i)->last=i;", "A4_COLUMN,i);"),
    ("the route of a stop under the full hold", "stop-hold", EVENT, 'if (!ok) { P("\\"unreached\\",\\"route\\":\\"unreached\\"}"); return; }', 'if (!ok) { P("\\"unreached\\",\\"route\\":"); row_name(l,e,p); P("}"); return; }'),
    ("a division forms one value", "divmod", RUNTIME, "if (e->part[j]) { ++r->formed;", "if (e->part[j]) {"),
    ("the pair takes the first name", "divmod", EVENT, "r->formed+(e->part[0]?3:1)", "r->formed+1"),
    ("remainder before quotient", "divmod", EVENT, "r->formed+1+j}", "r->formed+2-j}"),
    ("the dividend in place of the standing zero", "divmod-7-0", EVENT, "b->slot[0]=e->part[0]?e->part[0]:r->standing;", "b->slot[0]=e->part[0]?e->part[0]:x;"),
    ("a divisor of width 1 is zero", "divmod", EVENT, "op==A4_DIVMOD && m1_nat_zero(&y->n)", "op==A4_DIVMOD && y->width==1"),
    ("the count of dot/0293 one step short", "divmod", FUNCTIONS, "+2*b+3;", "+2*b+2;"),
    ("the buffer is not in T", "divmod", FUNCTIONS, "T+=B; ", ""),
    ("K of a short division", "divmod", EVENT, "N(x>=y?x-y+1:1)", "N(1)"),
    ("quotient digit not corrected by the third word", "", FUNCTIONS, "g*f>(r<<32|third)) --g;", "g*f>(r<<32|third)) g-=0;"),
    ("no adding back", "", FUNCTIONS, "if (next<carry) {", "if (0) {"),
    ("xor is or", "xor", FUNCTIONS, "op==A4_OR ? v|w : v^w", "op==A4_OR ? v|w : v|w"),
    ("a shift that loses 16 places", "shl", FUNCTIONS, "z->limbs[j]=(uint32_t)(pair>>(32-s));", "z->limbs[j]=(uint32_t)(pair>>(32-(s&15)));"),
    ("no manifest in the context", "and", RECORDS, 'P("},\\"possible_effects\\":[]}");', 'P("},\\"possible_effects\\":0}");'),
]


def look(k):
    name, words, unit, old, new = PLANTS[k]
    paths = sorted(glob.glob(os.environ["LOOM_STARTS"] + "/**/*.json", recursive=True))
    first = [p for p in paths if any(os.path.basename(p).startswith(w) or w in os.path.basename(p) for w in words.split())]
    n = 0

    def differs(d):
        data = rig.raw(d)
        try:
            image = rig.image(data, "production", [(unit, old, new)])
        except ValueError:
            return None
        return rig.judge(rig.reference(data, "ordinary"), rig.run(image, rig.a1_emit.prepare(data, "ordinary")[1]))
    for p in first + [p for p in paths if p not in first]:
        n += 1
        if f := differs(json.load(open(p))):
            return name, f"seen at start {n}, {os.path.basename(p)}", f
    for group in [*edges.divisions(), *edges.groups()][::1 if "digit" in name or "adding" in name else 3]:
        for d in group[::7]:
            n += 1
            if (f := differs(d)) and "quote capacity" not in f:
                return name, f"seen at edge {n}, {d['start']}", f
    asked = "mul,divmod,and,or,xor,shl,shr".split(",")
    for seed in range(1, 60):
        r = campaign.random.Random(f"seven {seed}")
        d = campaign.make(seed, asked * 4, "a4-pair", batch="E4", big=seed % 2)
        campaign.pooled(r, d)
        for _, v in campaign.variants(r, d, asked):
            n += 1
            if f := differs(v):
                return name, f"seen at drawn run {n}", f
    return name, f"NOT SEEN in {n} runs", ""


if __name__ == "__main__":
    seen = 0
    with rig.pool(4) as ex:
        for name, how, f in ex.map(look, range(len(PLANTS))):
            seen += how.startswith("seen")
            print(f"{how:60} {name}\n{'':8}{f[:110]}", flush=True)
    print(len(PLANTS), "planted,", seen, "seen")
