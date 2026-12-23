"""Logical faults in the runtime's text, each against 40 of the 505 documents and 60 drawn programs with calls (production images, both observers).
python3 -B faults.py FROM TO    0 is the run without a fault. None touches owners, room or indices."""
import json, sys, collections, time
import docs, rig
RT, NAT, REC, CASE, RULES, M1 = "m1_runtime.c", "m1_admission.c", "m1_records.c", "a1_case.h", "a1_rules.h", "m1_nat.c"
PLANTS = [
 ("no fault", None),
 ("price of add and sub one too high", (NAT, "a+b+r+2*(m+1)+4*p,1,1,false", "a+b+r+2*(m+1)+4*p+1,1,1,false")),
 ("a return keeps the visit of the inner payment", (RT, "    t->visit=f->origin.visit;\n", "")),
 ("a return keeps the inner activation (owner's pair)", (RT, "    t->activation=f->caller->number;\n", "")),
 ("depth test one frame early (level 63)", (RT, "!tail && f->level==A1_DEPTH", "!tail && f->level==A1_DEPTH-1")),
 ("position of a completed operand printed one off", (REC, 'P(",\\"position\\":"); N(pos); P(",\\"reference\\":"); ref(l,c->box);', 'P(",\\"position\\":"); N(pos-1); P(",\\"reference\\":"); ref(l,c->box);')),
 ("ordinal of the producer of an argument one off", (RT, "if (position) *position=(producer){e->i,r->im->visits[e->i],r->prefix};", "if (position) *position=(producer){e->i,r->im->visits[e->i],r->prefix+1};")),
 ("a site's second visit is numbered 1", (RT, "    ++*v;\n#ifdef LOOM_A3\n    r->im->visits[i]=*v;", "    if (!*v) ++*v;\n#ifdef LOOM_A3\n    r->im->visits[i]=*v;")),
 ("sample taken one step late (the next commit)", (RT, "    if (!strcmp(r->o->select_definition,r->im->nodes[e->i].definition) &&", "    static bool wait; if (wait) { wait=false; r->sampled=true; r->sample_cost=r->latest; r->sample_spent=r->spent; }\n    if (!strcmp(r->o->select_definition,r->im->nodes[e->i].definition) &&"
  , "r->sampled=true; r->sample_cost=r->latest; r->sample_spent=r->spent;\n    }\n}", "wait=true;\n    }\n}")),
 ("projection shows the last debit, not the sampled one", (REC, "amount(l,r->sample_cost,false)", "amount(l,r->latest,false)")),
 ("projection shows the final balances, not the sampled ones", (REC, "available(l,r,r->sampled?r->sample_spent:r->spent)", "available(l,r,r->spent)")),
 ("a stop before the quote comes after the quote (at the hold)", (RT, 'e.before=true; e.cause=r->o->stop_cause;', 'e.before=false; e.cause=r->o->stop_cause;')),
 ("construction checked before work (tuple, case)", (RT, "e->deficit=(pair_t){a1_short(r->o->work,r->spent.w+e->request.w),a1_short(r->o->construction,r->spent.c+e->request.c)};\n    if (e->deficit.w || e->deficit.c) { e->state=e->deficit.w?WORK:CONSTRUCTION; return true; }\n    if (!prepare_stop(r,f,e)) return false;\n    if (STOPPED(e)) return true;\n    block *b=e->box=allocate_block(n);", "e->deficit=(pair_t){a1_short(r->o->work,r->spent.w+e->request.w),a1_short(r->o->construction,r->spent.c+e->request.c)};\n    if (e->deficit.w || e->deficit.c) { e->state=e->deficit.c?CONSTRUCTION:WORK; return true; }\n    if (!prepare_stop(r,f,e)) return false;\n    if (STOPPED(e)) return true;\n    block *b=e->box=allocate_block(n);")),
 ("a grant that is just enough is refused (plain reads)", (RT, "return clamped(s)>=v; }", "return clamped(s)>v; }")),
 ("get of the last index is out of range", (RT, "if (e->index>=x->arity) return true;", "if (e->index+1>=x->arity) return true;")),
 ("get always gives slot 0", (RT, "e->box=x->slot[e->index];", "e->box=x->slot[0];")),
 ("width of a natural of two words one short", (M1, "*out = (n->count - 1) * 32 + bits;", "*out = (n->count - 1) * 32 + bits - (n->count > 1);")),
 ("no carry from one word to the next", (NAT, "carry=v>>32;", "carry=v>>63;")),
 ("the prefix in `bound` of a let is one early", (CASE, "t->bound=r->prefix;\n    return true;", "t->bound=r->prefix-1;\n    return true;")),
 ("payer of a parameter is the callee", (RT, "    t->payer=t->activation;\n#endif\n    t->holder=dest;", "    t->payer=f->number;\n#endif\n    t->holder=dest;")),
 ("a formed value's number does not advance", (RT, "if (e->box->state==PRIVATE) ++r->formed;", "if (e->box->state==PRIVATE && !r->formed) ++r->formed;")),
 ("zero of the pool keeps its label", (RT, "return m1_nat_zero(n)?(name){natural_zero,A1_CANONICAL}:(name){label,0};", "(void)natural_zero; (void)n; return (name){label,0};")),
]


def edits(k):
    p = PLANTS[k][1]
    return [] if p is None else [(p[0], *p[i:i + 2]) for i in range(1, len(p), 2)]


def one(job):
    k, data = job
    faults, _ = rig.compare(data, modes=("production",), edits=edits(k))
    return [(o, f) for _, o, f in faults]


def bank(k, rows, ex):
    seen, ends = 0, collections.Counter()
    first = ""
    for got in ex.map(one, [(k, d) for d in rows], chunksize=4):
        seen += bool(got)
        for o, f in got:
            ends[o] += 1
            first = first or f
    return seen, dict(ends), first


if __name__ == "__main__":
    a, b = docs.contributor(), docs.drawn()
    with rig.pool(2) as ex:
        for k in range(int(sys.argv[1]), int(sys.argv[2])):
            t = time.time()
            x, y = bank(k, a, ex), bank(k, b, ex)
            row = dict(k=k, fault=PLANTS[k][0], file=PLANTS[k][1] and PLANTS[k][1][0], contributor=x[0], drawn=y[0], by=[x[1], y[1]], first=[x[2][:150], y[2][:150]])
            with open("faults.jsonl", "a") as out: out.write(json.dumps(row) + "\n")
            print(k, PLANTS[k][0], "|", x[0], "of", len(a), "|", y[0], "of", len(b), x[1], y[1], "%.0fs" % (time.time() - t), "\n     ", x[2][:140], "\n     ", y[2][:140], flush=True)
