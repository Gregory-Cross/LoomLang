"""Which test sees which fact of RUNTIME.md? One fault at a time is planted in the runtime's text, and three banks are run against it.

  source env.sh ; python3 -B facts.py            all faults (about 5 minutes with 2 processes)
  python3 -B facts.py K12                        only the faults of these facts (whole words, more than one allowed)

A     the documents of compiler/m2/editions/E3/tests that the emitter gives a text for, judged by the rules of that set's own run.py against its
      stored answers: exit, every byte, and the live record of an exit 0 (blocks_allocated=blocks_freed, owners_acquired=owners_released, evidence ok)
B     the first 100 seeds of random_starts.py that have a text and an answer of the evaluator within 20 seconds, judged by lab.verdict
hand  the starts of `HAND` below, judged by lab.verdict

Environment: LOOM_REPO, LOOM_WORK, LOOM_EVALUATOR as in lab.py, which stands beside this file with shim/. random_starts.py: beside it, or LOOM_STARTS
names its folder. Nothing is written in LOOM_REPO: a fault is an edit of the text that a1_bundle.py returns, and every `old` must occur exactly once.
Production images, both observers, gcc -O0 with the set's other flags. The program's object is compiled once for each start; all units of the runtime
are one shared library, made anew for each fault, so a run differs from the recipe in the linking only.
If no bank sees a fault, the start get-1-of-2 also runs with a standard output that is too small for its last line (a stop of the machine).
A document counts once. `kinds`: 64 frames = it stops at the limit of frames, and not with the same bytes as without the fault; record = other bytes with exit 0; refused = exit 2 (a fault of the runtime); exit N; live = only the live record."""
import collections, hashlib, json, os, pickle, resource, shutil, signal, subprocess, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), os.environ.get("LOOM_STARTS", str(HERE))]
import lab, random_starts  # noqa: E402
SET = lab.REPO / "compiler/m2/editions/E3/tests"
sys.path.insert(0, str(SET))
import run as official  # noqa: E402
CC = ["gcc", "-std=c11", "-O0", "-fno-inline", "-fno-lto", "-fPIC", "-w", "-I", str(HERE / "shim")]
RT, REC, NAT, NUM, CASE, ANA, ORD, LIVE, CHILD = "m1_runtime.c", "m1_records.c", "m1_admission.c", "m1_nat.c", "a1_case.h", "a1_analysis.h", "a1_order.h", "live.c", "child.c"
TEXT = "program.c"      # the emitter's text; all other names are units of the runtime
POP = "    pop_set(r,false);\n"

# fact, what is planted, unit, old, new [, unit, old, new ...]
FAULTS = [
 ("K1", "the zero of the offer keeps its label", RT, "return m1_nat_zero(n)?(name){natural_zero,A1_CANONICAL}:(name){label,0};", "(void)natural_zero; (void)n; return (name){label,0};"),
 ("K1", "every literal has the value of the first", RT, "=c->made[c->literal[i]];", "=c->made[c->literal[0]];"),
 ("K1", "an offered none is not found, a second one is made", RT, "{ r->none=p; return true; }", "{}"),
 ("K1", "a pool block has one owner too many", RT, "b->pool=true; b->state=LIVE; b->refs=1;", "b->pool=true; b->state=LIVE; b->refs=2;"),
 ("K1", "a natural of two words is one digit too narrow", NUM, "*out = (n->count - 1) * 32 + bits;", "*out = (n->count - 1) * 32 + bits - (n->count > 1);"),
 ("K1", "the count of formed values starts at 1", RT, "run r={.im=im,.o=o,.sink=sink};", "run r={.im=im,.o=o,.sink=sink,.formed=1};"),
 ("K2", "the entry binds its parameter one commit early", RT, "        f->bound=r->prefix+1;\n        f->level=1;", "        f->bound=r->prefix;\n        f->level=1;"),
 ("K2", "the entry has level 2", RT, "        f->level=1;", "        f->level=2;"),
 ("K2", "the entry has no price", RT, "event e={.i=i,.request={1,0},", "event e={.i=i,.request={i!=0,0},"),
 ("K3", "landing: a payment does not pass a let on its way to an argument", RT, "|| (s->position==2 && r->im->nodes[s->parent].op==LET)))", "))"),
 ("K3", "landing: a payment does not pass an analysis", RT, "(r->im->nodes[s->parent].op==ANALYSIS || (", "(("),
 ("K3", "visit: a second visit has the number 1", RT, "    ++*v;\n#ifdef LOOM_A3\n    r->im->visits[i]=*v;", "    if (!*v) ++*v;\n#ifdef LOOM_A3\n    r->im->visits[i]=*v;"),
 ("K3", "visit: the copies of a shared operand count apart", RT, "uint64_t *v=r->im->visits+FIRST(r->im,i);\n    if (*v==A1_LIMIT) return fail(r,\"site visit\");", "uint64_t *v=r->im->visits+i;\n    if (*v==A1_LIMIT) return fail(r,\"site visit\");"),
 ("K3", "supplier: the ordinal in the ticket is one early", RT, "*t=(ticket){e->box,dst,f->number,r->prefix,r->im->visits[e->i],t->gen,false,e->i,0,", "*t=(ticket){e->box,dst,f->number,r->prefix-1,r->im->visits[e->i],t->gen,false,e->i,0,"),
 ("K3", "supplier: the visit in the ticket is always 1", RT, "*t=(ticket){e->box,dst,f->number,r->prefix,r->im->visits[e->i],t->gen,false,e->i,0,", "*t=(ticket){e->box,dst,f->number,r->prefix,1,t->gen,false,e->i,0,"),
 ("K3", "the check of work comes before the stop before the quote", RT, "    if (scheduled(r,i)) {\n        /* The visit counts.", "    if (scheduled(r,i) && a1_at_least(r->o->work,r->spent.w+1)) {\n        /* The visit counts."),
 ("K3", "a read that takes the last unit of work is refused", RT, "return clamped(s)>=v; }", "return clamped(s)>v; }"),
 ("K3", "the hold stop of a read is not seen", RT, "if ((s->op==CALL || HOLDS(r,i)) && !prepare_stop(r,f,&e)) goto cancel;", "if (s->op==CALL && !prepare_stop(r,f,&e)) goto cancel;"),
 ("K3", "the commit stop is not seen", RT, 'due(r,i,"commit")', "false"),
 ("K4", "order: construction before work, tuple and case", RT, "    e->request=(pair_t){sum+n+1,n+1};\n    if (e->request.w>SIZE_MAX-r->spent.w || e->request.c>SIZE_MAX-r->spent.c) return fail(r,\"account capacity\");\n    e->deficit=(pair_t){a1_short(r->o->work,r->spent.w+e->request.w),a1_short(r->o->construction,r->spent.c+e->request.c)};\n    if (e->deficit.w || e->deficit.c) { e->state=e->deficit.w?WORK:CONSTRUCTION; return true; }",
        "    e->request=(pair_t){sum+n+1,n+1};\n    e->deficit=(pair_t){a1_short(r->o->work,r->spent.w+e->request.w),a1_short(r->o->construction,r->spent.c+e->request.c)};\n    if (e->deficit.w || e->deficit.c) { e->state=e->deficit.c?CONSTRUCTION:WORK; return true; }"),
 ("K4", "order: construction before work, length", RT, "    e->request=(pair_t){width+1,width};\n    if (e->request.w>SIZE_MAX-r->spent.w || e->request.c>SIZE_MAX-r->spent.c) return fail(r,\"account capacity\");\n    e->deficit=(pair_t){a1_short(r->o->work,r->spent.w+e->request.w),a1_short(r->o->construction,r->spent.c+e->request.c)};\n    if (e->deficit.w || e->deficit.c) { e->state=e->deficit.w?WORK:CONSTRUCTION; return true; }",
        "    e->request=(pair_t){width+1,width};\n    e->deficit=(pair_t){a1_short(r->o->work,r->spent.w+e->request.w),a1_short(r->o->construction,r->spent.c+e->request.c)};\n    if (e->deficit.w || e->deficit.c) { e->state=e->deficit.c?CONSTRUCTION:WORK; return true; }"),
 ("K4", "order: construction before work, comparison", ORD, "e->state=e->deficit.w?WORK:CONSTRUCTION;", "e->state=e->deficit.c?CONSTRUCTION:WORK;"),
 ("K4", "order: construction before work, sum and difference", RT, "    if (e->deficit.w) {\n        e->state=WORK;\n#ifdef A1_PLANT_A5", "    if (e->deficit.w && !a1_short(r->o->construction,r->spent.c+e->q.lo)) {\n        e->state=WORK;\n#ifdef A1_PLANT_A5"),
 ("K4", "order: the hold stop before both checks, tuple and case", RT, "    if (e->deficit.w || e->deficit.c) { e->state=e->deficit.w?WORK:CONSTRUCTION; return true; }\n    if (!prepare_stop(r,f,e)) return false;\n    if (STOPPED(e)) return true;\n    block *b=e->box=allocate_block(n);",
        "    if ((e->deficit.w || e->deficit.c) && !HOLDS(r,e->i)) { e->state=e->deficit.w?WORK:CONSTRUCTION; return true; }\n    if (!prepare_stop(r,f,e)) return false;\n    if (STOPPED(e)) return true;\n    block *b=e->box=allocate_block(n);"),
 ("K4", "order: the hold stop before the check of construction, sum and difference", RT, "if (e->deficit.c) { e->state=CONSTRUCTION; return true; }", "if (e->deficit.c && !HOLDS(r,e->i)) { e->state=CONSTRUCTION; return true; }"),
 ("K4", "the hold stop of an operation is not seen", RT, "bool here=!e->before && HOLDS(r,e->i);", "bool here=!e->before && r->im->nodes[e->i].op<ADD && HOLDS(r,e->i);"),
 ("K4", "get: the last index is out of range", RT, "if (e->index>=x->arity) return true;", "if (e->index+1>=x->arity) return true;"),
 ("K4", "get: always field 0", RT, "e->box=x->slot[e->index];", "e->box=x->slot[0];"),
 ("K4", "add: no carry from one word to the next", NAT, "carry=v>>32;", "carry=v>>63;"),
 ("K4", "sub: no borrow from one word to the next", NAT, "borrow=a<limb(y,i)+borrow;", "borrow=0;"),
 ("K4", "compare: the lowest digit is not read", ORD, "i=number==A1_EQUAL?x->width:0;i-->0;)", "i=number==A1_EQUAL?x->width:0;i-->1;)"),
 ("K4", "price of a sum or a difference one too high", NAT, "a+b+r+2*(m+1)+4*p,1,1,false", "a+b+r+2*(m+1)+4*p+1,1,1,false"),
 ("K4", "a formed value's number does not advance", RT, "if (e->box->state==PRIVATE) ++r->formed;", "if (e->box->state==PRIVATE && !r->formed) ++r->formed;"),
 ("K4", "a wrong kind gives the empty tuple, not none", RT, "    e->box=r->none;\n    return true;", "    e->box=r->none->slot[0];\n    return true;"),
 ("K5", "the test of the depth at level 63", RT, "!tail && f->level==A1_DEPTH", "!tail && f->level==A1_DEPTH-1"),
 ("K5", "no test of the depth", RT, "!tail && f->level==A1_DEPTH", "!tail && f->level==SIZE_MAX"),
 ("K5", "a call does not advance the count of activations", RT, "    if (r->im->nodes[e->i].op==CALL) {\n        ++r->activation;", "    if (r->im->nodes[e->i].op==CALL) {\n        r->activation+=r->activation<2;"),
 ("K5", "visits[i] of a call is one too low after its record", RT, "        r->called=e->i;", "        r->called=e->i; if (r->im->visits[e->i]>1) --r->im->visits[e->i];"),
 ("K6", "a call in last place is tested for its depth too", RT, "s->op==CALL && !tail && f->level", "s->op==CALL && (tail || !tail) && f->level"),
 ("K6", "a call in last place has no price", RT, "    if (primitive) {\n#ifdef LOOM_A2\n        if (!attempt", "    if (tail) e.request.w=0;\n    if (primitive) {\n#ifdef LOOM_A2\n        if (!attempt"),
 ("K7", "the places are not emptied", RT, "im->positions[r->used++]=(producer){0};", "++r->used;"),
 ("K7", "every set has its places at the front", RT, "*a=(argument_set){f->number,site,r->used};", "*a=(argument_set){f->number,site,0};"),
 ("K7", "the last set of the table is not used", RT, "if (r->depth==im->set_count)", "if (r->depth+1==im->set_count)"),
 ("K8", "the payer is the new activation", RT, "    t->payer=t->activation;\n#endif\n    t->holder=dest;", "    t->payer=f->number;\n#endif\n    t->holder=dest;"),
 ("K8", "the ticket keeps the old activation", RT, "    t->holder=dest;\n    t->activation=f->number;", "    t->holder=dest;"),
 ("K9", "the set stays", RT, POP + "}\nvoid a1_abandon", "    (void)r;\n}\nvoid a1_abandon"),
 ("K9", "the set goes, its places stay taken", RT, "    r->used=a->offset;\n", ""),
 ("K10", "the prefix `bound` is one early", CASE, "t->bound=r->prefix;\n    return true;", "t->bound=r->prefix-1;\n    return true;"),
 ("K10", "the origin of a bare none is lost at the let", CASE, "t->bound=r->prefix;\n    return true;", "t->bound=r->prefix; t->origin=(producer){0};\n    return true;"),
 ("K11", "the visit does not count from the second on", ANA, "    ++*v;\n    open_subject", "    if (!*v) ++*v;\n    open_subject"),
 ("K11", "the copies of a shared operand count apart", ANA, "r->im->visits+FIRST(r->im,i); /* the copies", "r->im->visits+i; /* the copies"),
 ("K11", "the subject's prefix is one early", ANA, "*q=(open_subject){i,f->number,*v,r->prefix};", "*q=(open_subject){i,f->number,*v,r->prefix-1};"),
 ("K11", "the last subject of the table is not used", ANA, "if (r->open==r->im->subject_count)", "if (r->open+1==r->im->subject_count)"),
 ("K12", "answer: the bare none has the number of the last path", ANA, "?(int)k:-1;", "?(int)(k==paths?paths-1:k):-1;"),
 ("K12", "answer: the else has the number after it", ANA, "?(int)k:-1;", "?(int)k+(k==s->alternative && k<paths):-1;"),
 ("K12", "answer: a case that no arm names gives none", ANA, "        kept=NULL;\n", "        if (k<s->alternative) kept=NULL; else k=paths;\n"),
 ("K12", "bare none: no origin", ANA, "            next.origin=(producer){i,q->visit,0};\n", ""),
 ("K12", "bare none: another payment stands for it", ANA, "next.ordinal=t->ordinal;", "next.ordinal=r->prefix+1;"),
 ("K12", "variable: `bound` is the prefix of the start", ANA, "next.bound=r->prefix;", "next.bound=q->prefix;"),
 ("K12", "variable: it holds the subject, not the payload", ANA, "kept=b->slot[0]; to=", "kept=(block *)b; to="),
 ("K12", "variable: its new owner is not counted", ANA, "++kept->refs; live_acquire();", "++kept->refs;"),
 ("K12", "the subject stays open", ANA, "    --r->open;\n", ""),
 ("K12", "the subject is released before the variable has its ticket", ANA, "while (at<im->capacity && im->tickets[at].box) ++at;", "while (at<im->capacity && im->tickets[at].box && im->tickets+at!=t) ++at;"),
 ("K13", "the generation does not advance", RT, "*t=(ticket){.gen=t->gen+1u};\n    live_release();", "*t=(ticket){.gen=t->gen};\n    live_release();"),
 ("K13", "refcount: the block keeps the owner", RT, "    live_release();\n    return drop(r,b);", "    live_release();\n    (void)b; return true;"),
 ("K13", "refcount: a value that dies does not release its slots", RT, "        if (!--b->refs) died(r,b);", "        if (0) died(r,b);"),
 ("K13", "the ticket is not freed", RT, "    *t=(ticket){.gen=t->gen+1u};\n    live_release();\n    return drop(r,b);", "    (void)b; return true;"),
 ("K13", "the release is not counted", RT, "    live_release();\n    return drop(r,b);", "    return drop(r,b);"),
 ("K14", "the visit of the payment inside is kept", RT, "    t->visit=f->origin.visit;\n", ""),
 ("K14", "the site of the payment inside is kept", RT, "    t->site=f->origin.site;\n", ""),
 ("K14", "the ordinal of the payment inside is kept", RT, "    t->ordinal=f->origin.ordinal;\n", ""),
 ("K14", "the ticket keeps the activation inside", RT, "    t->activation=f->caller->number;\n", ""),
 ("K14", "the origin of a bare none is kept", RT, "    t->origin=(producer){0}; /* for the caller", "    /* for the caller"),
 ("K15", "the frame keeps its number", RT, "    f->number=r->activation;\n    f->bound", "    f->bound"),
 ("K15", "`bound` stays the first call's", RT, "    f->bound=r->prefix;\n    return true;\n}\n#ifdef LOOM_A3\n#include", "    return true;\n}\n#ifdef LOOM_A3\n#include"),
 ("K15", "`level` advances", RT, "    f->number=r->activation;\n    f->bound", "    f->number=r->activation; ++f->level;\n    f->bound"),
 ("K15", "`origin` becomes the jump's payment", RT, "    f->number=r->activation;\n    f->bound", "    f->number=r->activation; f->origin=(producer){i,r->im->visits[i],r->prefix};\n    f->bound"),
 ("K15", "the arguments land in the other order", RT, "*from=argument(r,f,s,j),*to=f->cells+j;", "*from=argument(r,f,s,j),*to=f->cells+s->arity-1-j;"),
 ("K15", "the payer is the new activation", RT, "        t->payer=t->activation;\n#endif\n        t->activation=r->activation;", "        t->payer=r->activation;\n#endif\n        t->activation=r->activation;"),
 ("K15", "the set stays", RT, POP + "    f->number", "    f->number"),
 ("K16", "the ticket of the result keeps its activation", RT, "t->holder=r->result; t->activation=0;", "t->holder=r->result;"),
 ("K16", "the source stays full", RT, "t->activation=0;\n    *src=(cell){0};", "t->activation=0;"),
 ("K16", "another value goes out: the input", RT, "*r->result=*src; t->holder=r->result;", "if (r->input!=t->box) { ++r->input->refs; live_acquire(); --t->box->refs; live_release(); t->box=src->box=r->input; }\n    *r->result=*src; t->holder=r->result;"),
 ("K17", "sample: the last debit, not the selected one", REC, "amount(l,r->sample_cost,false)", "amount(l,r->latest,false)"),
 ("K17", "sample: the final balances, not those of the selected event", REC, "available(l,r,r->sampled?r->sample_spent:r->spent)", "available(l,r,r->spent)"),
 ("K17", "sample: any visit of the selected site", RT, " &&\n        clamped(r->o->select_visit)==r->im->visits[e->i]) {", ") {"),
 ("K17", "sample: before the debit", RT, "r->sample_cost=r->latest; r->sample_spent=r->spent;", "r->sample_cost=r->latest; r->sample_spent=(pair_t){r->spent.w-e->request.w,r->spent.c-e->request.c};"),
 ("K17", "value: a slot is read in the other order", REC, "v=c->tuple->slot[c->next++];", "v=c->tuple->slot[c->tuple->arity-1-c->next++];"),
 ("K17", "stop: the axis is always work", REC, '    return state==WORK?"work":"construction";\n#endif', '    (void)state; return "work";\n#endif'),
 ("K18", "a full cell with an index above 0 is left at the sweep", RT, "    if (!c->box) return cleanup || fail", "    if (cleanup && i && i!=SIZE_MAX) return true;\n    if (!c->box) return cleanup || fail"),
 ("K18", "only cell 0 of a callee is left at the sweep", RT, "    if (!c->box) return cleanup || fail", "    if (cleanup && !i && f->caller) return true;\n    if (!c->box) return cleanup || fail"),
 ("K18", "an empty cell is a fault at the sweep too", RT, "if (!c->box) return cleanup || fail(", "(void)cleanup; if (!c->box) return fail("),
 ("K18", "the sets are not abandoned", RT, "while (r->depth && r->im->sets[r->depth-1].number==f->number) pop_set(r,true);", "(void)r; (void)f;"),
 ("K19", "a waiting operand is printed from the cell of the next node", REC, "size_t site=p->args[j];\n#else", "size_t site=p->args[j]; if (r->im->nodes[site+1].dest!=r->im->nodes[site].dest && destination(r,f,site+1)->box) ++site;\n#else"),
 ("K19", "the calls that wait in callers are left out", REC, "        while (frame->caller!=previous) {", "        if (primitive==CALLS) previous=f->caller;\n        while (frame->caller!=previous) {"),
 ("K19", "a parameter's `bound_by_commit` is the entry of the frame, not the last jump", REC, "N(f->bound); }\n        }", "N(f->origin.ordinal); }\n        }"),
 ("K19", "a let's variable is printed with the prefix of the read", REC, "N(t->bound); P(\",\"); supplier", "N(r->prefix); P(\",\"); supplier"),
 ("K19", "a waiting operand's position is one off", REC, 'P(",\\"position\\":"); N(pos); P(",\\"reference\\":"); ref(l,c->box);', 'P(",\\"position\\":"); N(pos-1); P(",\\"reference\\":"); ref(l,c->box);'),
 ("K19", "the width that a waiting field adds is 1", REC, 'P("{\\"access\\":\\"argument-contribution\\",\\"contribution\\":"); N(b->width);', 'P("{\\"access\\":\\"argument-contribution\\",\\"contribution\\":"); N(1);'),
 ("K19", "a line has the number of the ticket (a waiting operand's position plus the ticket's index)", REC, 'P(",\\"position\\":"); N(pos); P(",\\"reference\\":"); ref(l,c->box);', 'P(",\\"position\\":"); N(pos+(c->index>9)); P(",\\"reference\\":"); ref(l,c->box);'),
 ("K20", "a predicted stop ends as the memory guard's", RT, "r.stop==HOST && !r.planted_guard && !r.controlled)", "r.stop==HOST && !r.planted_guard)"),
 ("K20", "a cut ends with exit 3", RT, "    *why=r.fault;\n    return status;", "    if (status==M1_DONE && r.stop==WORK) { status=M1_INCOMPLETE; r.fault=\"cut\"; }\n    *why=r.fault;\n    return status;"),
 ("K20", "the pool is not released", RT, "{ live_pool_close(); drop(r,r->pool[i]); }\n    free(r->literals);", "{}\n    free(r->literals);"),
 ("K20", "a line feed is written at the end", RT, "    close_run(&r); /* before", "    if (r.stop==PAID && r.prefix) (void)fwrite(\"\\n\",1,1,sink);\n    close_run(&r); /* before"),
 ("K21", "the text's `full destination` strings are one letter", TEXT, "full destination ", "f"),
 ("K21", "the text's `empty` strings are empty", TEXT, '"empty ', '"'),
]

# READ, NOT RUN: a twin of the project's own scripts that aims at the fact, by file and line in compiler/m2
TWINS = {
 "K1": "development/e3_shared.py:45 (a copy's literal is looked up at itself); development/a1_kinds.py:152-155, 161 (constants, text of edition 2)",
 "K2": "none found",
 "K3": "development/a1_analysis.py:95 (landing through an analysis; none through a let found); development/e3_shared.py:41-42 (visits of copies); development/e3_stops.py:47-51 (the three boundaries); machine/call_twins.py:110 G17-visit, :113 G34-after-hold",
 "K4": "development/a1_case.py:120-121, 154; development/a1_order.py:106-115, 125; development/a1_kinds.py:232-236; development/e3_stops.py:54-63, 78-81. None for the order of the checks found",
 "K5": "machine/call_twins.py:86 DC2-twin (level 50); development/e3_stops.py:75-76 (cause of a held stop at level 64); development/a1_rules.py:151",
 "K6": "none found. Starts without a fault that would see it: development/a1_jumps.py:180 deep-then-loop",
 "K7": "machine/call_twins.py:35 A435 (one place too few)",
 "K8": "development/a1_rules.py:113, 115 (payer); machine/call_twins.py:61 CP1-move (the text does not empty the argument's cell)",
 "K9": "machine/call_twins.py:22 A432 (the wrong set is closed)",
 "K10": "development/a1_case.py:117-119",
 "K11": "development/a1_analysis.py:87, 117, 124",
 "K12": "development/a1_analysis.py:83-85, 89-91, 94, 99, 110-116, 126",
 "K13": "development/a1_release.py:128-160; machine/call_twins.py:17 A431, :26 A433, :70 CP3b, :95 DC6x, :116 TJ1; development/a1_jumps.py:87, 92 (generation)",
 "K14": "development/a1_analysis.py:92 (origin); machine/call_twins.py:38 CA1-set, :41 CA1-ticket, :73 CP4. None for the site or the visit found",
 "K15": "development/a1_jumps.py:83-96, 109; development/a1_rules.py:114, 116 (payer). None for the level or the origin found",
 "K16": "none that plants in a1_move found (development/a1_release.py:75 has a dead block at a move)",
 "K17": "development/a1_case.py:151 (a value's second path). None for the sample found",
 "K18": "machine/call_twins.py:55 CB3x, :58 CP1, :64 CP1-omit, :83 CL1s, :89 DC3x; development/a1_frames.py:443-452 (assembly without its cleanup)",
 "K19": "development/a1_case.py:118-119, 153; development/a1_analysis.py:88, 96-100; development/a1_rules.py:146-148, 153",
 "K20": "development/e3_stops.py:52; development/a1_release.py:138-141",
 "K21": "none found",
}


def one(sites, root="n0", p=("p",)):
    return dict(parameters=list(p), root=root, sites=sites)


def start(name, definitions, pool=None, W=10**6, C=10**6, selection=("d", "entry", 1), schedule="no-external-interruption", offered=None, builtin=()):
    pool = pool or {"v1": 1, "v2": 2}
    return {"batch": "E3", "start": name, "pool": pool, "builtin_pool": list(builtin), "admissions": {"h0": offered or list(pool)[0]}, "offered": ["h0"],
            "grant": {"W": W, "C": C}, "declarations": [["a", 2]], "program": {"entry": "d", "definitions": definitions}, "selection": list(selection),
            "context": {"admission": "A0", "admission_map": "M", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"},
                        "export": "b", "program": "P", "schedule": schedule, "scope": "serial-root"}}


HAND = [
 # d(p)=f(p), f(x)=f(x)+1: an activation pays one read and one call, the entry 1. W=127 ends in the 64th activation, before the limit of 64
 start("64th-frame", dict(d=one({"n0": ["call", "f", ["n1"]], "n1": ["local", "d.p"]}),
                          f=one({"n0": ["prim", "add", ["n1", "n3"]], "n1": ["call", "f", ["n2"]], "n2": ["local", "f.x"], "n3": ["literal", "v1"]}, p="x")), W=127),
 # both parts of the price are short
 start("tuple-both-short", dict(d=one({"n0": ["tuple", ["n1"]], "n1": ["local", "d.p"]})), W=2, C=0),
 start("length-both-short", dict(d=one({"n0": ["length", "n1"], "n1": ["local", "d.p"]})), pool=dict(t=["tuple", ["v", "v"]], v=1), W=2, C=0),
 start("compare-both-short", dict(d=one({"n0": ["prim", "compare", ["n1", "n1"]], "n1": ["local", "d.p"]})), W=3, C=0),
 start("add-both-short", dict(d=one({"n0": ["prim", "add", ["n1", "n1"]], "n1": ["local", "d.p"]})), W=3, C=0),
 start("tuple-short-and-hold", dict(d=one({"n0": ["tuple", ["n1"]], "n1": ["local", "d.p"]})), W=2, C=5, schedule=dict(selection=["d", "n0", 1], after="hold", cause="timer")),
 start("add-short-and-hold", dict(d=one({"n0": ["prim", "add", ["n1", "n1"]], "n1": ["local", "d.p"]})), C=0, schedule=dict(selection=["d", "n0", 1], after="hold", cause="timer")),
 start("no-work-and-before-quote", dict(d=one({"n0": ["local", "d.p"]})), W=1, schedule=dict(selection=["d", "n0", 1], after="before-quote", cause="timer")),
 start("get-1-of-2", dict(d=one({"n0": ["get", "n1", "n4"], "n1": ["tuple", ["n2", "n3"]], "n2": ["local", "d.p"], "n3": ["literal", "b"], "n4": ["literal", "one"]})), pool=dict(a=2, b=3, one=1)),
 start("carry", dict(d=one({"n0": ["prim", "add", ["n1", "n2"]], "n1": ["local", "d.p"], "n2": ["literal", "one"]})), pool=dict(a=2**32 - 1, one=1)),
 start("borrow", dict(d=one({"n0": ["prim", "sub", ["n1", "n2"]], "n1": ["local", "d.p"], "n2": ["literal", "one"]})), pool=dict(a=2**64, one=1)),
 # f calls itself 60 times inside a let, so the last f has level 62, and it calls g, level 63, which calls h, level 64. h calls itself in last place
 start("jump-in-the-64th-frame", dict(d=one({"n0": ["call", "f", ["n1"]], "n1": ["local", "d.p"]}),
     f=one({"n0": ["case_of", "n1", "order", [[2, "n4"]], "n8"], "n1": ["prim", "compare", ["n2", "n3"]], "n2": ["local", "f.x"], "n3": ["literal", "v0"],
            "n4": ["let", "n5", "n9"], "n5": ["call", "f", ["n6"]], "n6": ["prim", "sub", ["n7", "n10"]], "n7": ["local", "f.x"], "n10": ["literal", "v1"],
            "n9": ["local", "f.n4"], "n8": ["let", "n11", "n12"], "n11": ["call", "h", ["n13"]], "n13": ["literal", "v1"], "n12": ["local", "f.n8"]}, p="x"),
     h=one({"n0": ["case_of", "n1", "order", [[2, "n4"]], "n8"], "n1": ["prim", "compare", ["n2", "n3"]], "n2": ["local", "h.y"], "n3": ["literal", "v0"],
            "n4": ["call", "h", ["n6"]], "n6": ["prim", "sub", ["n7", "n10"]], "n7": ["local", "h.y"], "n10": ["literal", "v1"], "n8": ["local", "h.y"]}, p="y")),
     pool=dict(v61=61, v0=0, v1=1)),
 # 70 turns in one frame, and each turn calls g
 start("70-turns-with-a-call", dict(d=one({"n0": ["call", "f", ["n1"]], "n1": ["local", "d.p"]}),
     f=one({"n0": ["case_of", "n1", "order", [[2, "n4"]], "n8"], "n1": ["prim", "compare", ["n2", "n3"]], "n2": ["local", "f.x"], "n3": ["literal", "v0"],
            "n4": ["call", "f", ["n6"]], "n6": ["prim", "sub", ["n7", "n10"]], "n7": ["call", "g", ["n9"]], "n9": ["local", "f.x"], "n10": ["literal", "v1"], "n8": ["local", "f.x"]}, p="x"),
     g=one({"n0": ["local", "g.y"]}, p="y")), pool=dict(v70=70, v0=0, v1=1)),
 # calls without end: E stops for its work after 350 activations, the program at 64. Its table has 319 tickets
 start("350-waiting-calls", dict(d=one({"n0": ["call", "f", ["n1"]], "n1": ["local", "d.p"]}),
     f=one({"n0": ["prim", "add", ["n1", "n3"]], "n1": ["call", "f", ["n2"]], "n2": ["local", "f.x"], "n3": ["literal", "v1"]}, p="x")), W=701),
 # a natural is no case of the choice a, so the analysis gives none by itself
 start("bare-none-in-a-let", dict(d=one({"n0": ["let", "n1", "n4"], "n1": ["case_of", "n2", "a", [[0, "n3"]], "n5"], "n2": ["local", "d.p"], "n3": ["literal", "v1"],
     "n5": ["literal", "v1"], "n4": ["local", "d.n0"]}))),
 start("let-as-an-argument", dict(d=one({"n0": ["call", "f", ["n1"]], "n1": ["let", "n2", "n3"], "n2": ["local", "d.p"], "n3": ["local", "d.n1"]}), f=one({"n0": ["local", "f.x"]}, p="x"))),
 # the first argument of the outer call is obtained when the inner one opens its set
 start("a-call-as-second-argument", dict(d=one({"n0": ["call", "f", ["n1", "n2"]], "n1": ["local", "d.p"], "n2": ["call", "f", ["n3", "n4"]], "n3": ["literal", "v2"], "n4": ["literal", "v1"]}),
     f=one({"n0": ["local", "f.y"]}, p=("x", "y")))),
]


def digest(*x):
    return hashlib.sha256(repr(x).encode()).hexdigest()[:20]


def program(c):
    """The image of this text without a runtime in it."""
    def make(at):
        (at / "program.c").write_bytes(c)
        subprocess.run([*CC, "-I", BASE, "-c", at / "program.c", "-o", at / "program.o"], check=True)
        subprocess.run(["gcc", at / "program.o", "-L", BASE, "-lloom", "-o", at / "image"], check=True)
    return lab.once(lab.WORK / "programs" / digest(CC, c), make) / "image"


def library(units):
    def make(at):
        for n, b in units.items():
            (at / n).write_bytes(b)
        for n in [*(at / n for n in units if n.endswith(".c")), HERE / "shim/shim.c"]:
            subprocess.run([*CC, "-I", at, "-c", n, "-o", at / (n.stem + ".o")], check=True)
        subprocess.run(["gcc", "-shared", *sorted(at.glob("*.o")), "-o", at / "libloom.so"], check=True)
    return lab.once(lab.WORK / "libraries" / digest(CC, sorted(units.items())), make)


def ask(image, wire, lib):
    """(exit, stdout, stderr, live record or None)"""
    rr, rw = os.pipe(); lr, lw = os.pipe()
    env = dict(PATH="/usr/bin", LOOM_M1_READY=str(rw), LOOM_M2_LIVE=str(lw), LOOM_M2_CHALLENGE="0" * 32, LD_LIBRARY_PATH=str(lib))
    with tempfile.TemporaryFile(dir=lab.WORK) as out, tempfile.TemporaryFile(dir=lab.WORK) as err:
        try:
            try:
                code = subprocess.run([str(image)], input=wire, stdout=out, stderr=err, env=env, pass_fds=(rw, lw), timeout=10).returncode
            except subprocess.TimeoutExpired:
                return "timeout", b"", b"", None
            os.set_blocking(lr, False)
            try: live = os.read(lr, 8192)
            except BlockingIOError: live = b""
        finally:
            for fd in (rr, rw, lr, lw): os.close(fd)
        out.seek(0); err.seek(0)
        return code, out.read(), err.read(), json.loads(live) if live.endswith(b"}\n") else None


def unsent(lib):
    """What a run says whose last line can't be written whole: a stop of the machine, outside the theorem. Asked only if no bank sees the fault."""
    item = next(r for r in ITEMS if r[1] == "get-1-of-2")
    size = len(item[4]["ordinary"][1]) - 1
    def less():
        signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
        resource.setrlimit(resource.RLIMIT_FSIZE, (size, size))
    rr, rw = os.pipe(); lr, lw = os.pipe()
    env = dict(PATH="/usr/bin", LOOM_M1_READY=str(rw), LOOM_M2_LIVE=str(lw), LOOM_M2_CHALLENGE="0" * 32, LD_LIBRARY_PATH=str(lib))
    with tempfile.TemporaryFile(dir=lab.WORK) as out:
        p = subprocess.run([str(item[2])], input=item[3]["ordinary"], stdout=out, stderr=subprocess.PIPE, env=env, pass_fds=(rw, lw), timeout=10, preexec_fn=less)
    for fd in (rr, rw, lr, lw): os.close(fd)
    return "exit %s, %s" % (p.returncode, p.stderr.decode().strip().removeprefix("m1 child: "))


def limits():
    resource.setrlimit(resource.RLIMIT_FSIZE, (64 << 20,) * 2)       # a fault can print without end


def prepared(job):
    """(bank, name, image, {observer: wire}, {observer: what is due}) or the reason why there is none."""
    bank, name, raw = job
    try:
        c = lab.text(raw)
        wires = {o: lab.a1_emit.prepare(raw, o)[1] for o in lab.OBSERVERS}
    except (Exception, SystemExit) as e:
        return bank, name, "%s: %s" % (type(e).__name__, str(e)[-90:])
    prefix, shared = lab.units(raw)
    if shared != UNITS: return bank, name, "other units"
    due = None
    if bank != "A":
        due = {o: lab.reference(raw, o) for o in lab.OBSERVERS}
        if any(d[0] == "timeout" for d in due.values()): return bank, name, "no answer of the evaluator in 20 seconds"
    return bank, name, program(prefix + c), wires, due, prefix + c, "rules" in raw.decode() and b"RULES" in c


def judged(item, lib, plain):
    """One word for how this start sees the fault, or None. `plain`: the answers without a fault, to compare the runs that end at 64 frames."""
    bank, name, image, wires, due = item[:5]
    got = {o: ask(image, wires[o], lib) for o in lab.OBSERVERS}
    seen = []
    if bank == "A":
        row, late = SUITE["rows"][name], SUITE["compiled"]["not_run"].get(name, {})
        for o, (code, out, err, live) in got.items():
            if code == "timeout": seen.append("no end"); continue
            sound = code != 0 or live and live["blocks_allocated"] == live["blocks_freed"] and live["owners_acquired"] == live["owners_released"] and live["evidence"] == "ok"
            words = SUITE["compiled"]["words"].get(name, {}).get(o) or official.due_words(row["answers"][o])
            stored, answer = SUITE["records"].get((name, o)), (code, out, err.decode("utf-8", "replace"))
            if any(official.stack_guard(g[1]) for g in got.values()):          # as in run.py: a run that ends at 64 frames is NOT RUN if compiled.json lists it
                bad = official.before_the_stop(row["answers"][o], stored, answer, late.get("lines")) if late.get("kind") == "frames" else "it stopped for its stack"
            else: bad = official.judge(row["answers"][o], stored, answer, words, [])
            if bad: seen.append({0: "record", 2: "refused"}.get(code, "exit %s" % code))
            elif not sound: seen.append("live")
    else:
        for o in lab.OBSERVERS:
            v = lab.verdict(due[o], got[o])
            if v == "64 frames":           # incomplete, not wrong (CONFORMANCE.md): the lines before the stopped event must be right
                lines = got[o][1].splitlines()
                n = next(k for k, line in enumerate(lines) if b'"phase":"HostStop"' in line)
                if plain and plain[o] == digest(got[o][1]) or not plain and lines[:n] == due[o][1].splitlines()[:n]: v = "equal"
            if v != "equal":
                code = got[o][0]
                seen.append("live" if v in ("count", "held") else v if v in ("timeout", "64 frames") else {0: "record", 2: "refused"}.get(code, "exit %s" % code))
    return name, max(seen, key=seen.count) if seen else None, {o: digest(g[1]) for o, g in got.items()}


def one_run(job):
    k, lib, text = job
    item = ITEMS[k]
    if text:
        changed = item[5]
        for old, new in text: changed = changed.replace(old.encode(), new.encode())
        item = (*item[:2], program(changed), *item[3:])
    return judged(item, lib, PLAIN.get((item[0], item[1])))


def planted(edits):
    """(units, edits of the text)"""
    units, text = dict(UNITS), []
    for i in range(0, len(edits), 3):
        n, old, new = edits[i:i + 3]
        if n == TEXT: text.append((old, new)); continue
        assert units[n].count(old.encode()) == 1, ("must occur once", n, units[n].count(old.encode()), old)
        units[n] = units[n].replace(old.encode(), new.encode())
    return units, text


def bank(ex, edits):
    units, text = planted(edits)
    lib = library(units)
    seen = {b: [] for b in "AB"} | {"hand": []}
    answers = {}
    for k, (name, how, out) in enumerate(ex.map(one_run, [(k, lib, text) for k in range(len(ITEMS))], chunksize=8)):
        b = ITEMS[k][0]
        answers[b, name] = out
        if how: seen[b].append((name, how, ITEMS[k][6]))
    if not edits or not any(seen.values()): seen["unsent"] = unsent(lib)
    if lib != BASE: shutil.rmtree(lib)
    return seen, answers


def shown(rows, n, a=False):
    if not rows: return "0 of %d" % n
    kinds = collections.Counter(h for _, h, _ in rows)
    s = "%d of %d (%s; %s)" % (len(rows), n, rows[0][0], ", ".join("%s %d" % x for x in kinds.most_common()))
    if a and all(r for *_, r in rows): s += " ALL WITH RULES"
    return s


def main():
    global SUITE, UNITS, BASE, ITEMS, PLAIN
    limits()
    suite = official.load()
    SUITE = dict(suite, rows={r["name"]: r for r in suite["expected"]})
    documents = [("A", n, raw[:-1] if raw.endswith(b"\n") else raw) for n, raw in sorted(suite["documents"].items())]
    hand = [("hand", d["start"], lab.raw(d)) for d in HAND]
    UNITS = lab.units(hand[0][2])[1]
    BASE = library(UNITS)
    PLAIN = {}
    drawn = (("B", "seed %d" % i, lab.raw(random_starts.make(i, ("add", "sub", "compare"), "a3b-pair", big=i % 3 == 0))) for i in range(1, 400))
    store = lab.WORK / ("items-%s.pickle" % digest(sorted(UNITS.items()), documents, hand, "3"))
    if store.exists(): ITEMS, why = pickle.loads(store.read_bytes())
    else:
        with ProcessPoolExecutor(2) as ex: rows = list(ex.map(prepared, [*documents, *hand, *drawn], chunksize=8))
        why = collections.Counter(r[2] if r[0] != "A" else "refused by the emitter or its reader" if "not supported yet" not in r[2] else "rules that may not match" for r in rows if len(r) == 3 and r[0] != "B")
        good = [r for r in rows if len(r) > 3]
        ITEMS = [r for r in good if r[0] != "B"] + [r for r in good if r[0] == "B"][:100]
        store.write_bytes(pickle.dumps((ITEMS, why)))
    n = collections.Counter(r[0] for r in ITEMS)
    print("A: %d of %d documents have a text (%d of them with rules). Without: %s." % (n["A"], len(documents), sum(r[6] for r in ITEMS if r[0] == "A"), dict(why)))
    rows = [SUITE["rows"][r[1]]["answers"]["ordinary"]["ending"] for r in ITEMS if r[0] == "A"]
    enter = [x for x in rows if x.split()[0] in ("cut", "return", "stop")]
    print("   %d of them enter the program: %s. The others end before the entry, with a report or a refusal." % (len(enter), ", ".join("%s %d" % x for x in sorted(collections.Counter(enter).items()))))
    print("B: %d drawn starts, seeds %s to %s. hand: %d starts." % (n["B"], next(r[1] for r in ITEMS if r[0] == "B")[5:], ITEMS[-1][1][5:], n["hand"]))
    with ProcessPoolExecutor(2, initializer=limits) as ex: seen, answers = bank(ex, [])
    print("-- | no fault | A %s | B %s | hand %s" % (shown(seen["A"], n["A"]), shown(seen["B"], n["B"]), shown(seen["hand"], n["hand"])), flush=True)
    whole = seen.pop("unsent")
    if any(seen.values()): print("STOPPED: there are differences without a fault.", seen); return 1
    PLAIN = answers
    facts = sys.argv[1:]
    with ProcessPoolExecutor(2, initializer=limits) as ex:
        for fact, what, *edits in FAULTS:
            if facts and fact not in facts: continue
            seen, _ = bank(ex, edits)
            hand = "; ".join("%s: %s" % (x, h) for x, h, _ in seen["hand"]) or "nothing"
            if "unsent" in seen: hand += ". Last line not writable: " + ("as without the fault (%s)" % whole if seen["unsent"] == whole else "%s, without the fault %s" % (seen["unsent"], whole))
            print("%s | %s | A %s | B %s | hand %s" % (fact, what, shown(seen["A"], n["A"], True), shown(seen["B"], n["B"], True), hand), flush=True)
    print("\nREAD, NOT RUN: twins in compiler/m2 that aim at the fact")
    for fact, rows in TWINS.items():
        if not facts or fact in facts: print("%s | %s" % (fact, rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
