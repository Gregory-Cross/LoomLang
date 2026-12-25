"""plant.py: faults in the runtime, each in one line; does joint.py see it? In brackets: which supposition is broken"""
import joint,j1,j2,j3,j4,sys
PART=int(sys.argv[1])
F=[("r_match: a rule's variable gets the argument, not the payload","a1_rules.h","(void)a1_fits(r,head+j,j+1,&b,&depth,NULL);\n        while","while"),
("r_match: con0 takes any payload","a1_rules.h","return (*at)->kind==A1_TUPLE && !(*at)->arity?FITS:NOT_EMPTY;","return FITS;"),
("r_match: the number of the choice isn't asked for","a1_rules.h","if (b->tag.choice!=asked->choice || b->tag.number!=asked->number) return OTHER_TAG;","if (b->tag.number!=asked->number) return OTHER_TAG;"),
("r_step: a stop before the quote comes only at the first visit","m1_runtime.c","!strcmp(o->stop_occurrence,s->occ) && clamped(o->stop_visit)==r->im->visits[i];\n}\n#define scheduled(r,i) due(r,i,\"before-quote\")","!strcmp(o->stop_occurrence,s->occ) && clamped(o->stop_visit)==r->im->visits[i];\n}\n#define scheduled(r,i) (due(r,i,\"before-quote\") && r->im->visits[i]==1)"),
("r_call: a stop at commit is passed over at a call","m1_runtime.c","if (e.state==PAID && due(r,i,\"commit\"))","if (e.state==PAID && s->op!=CALL && due(r,i,\"commit\"))"),
("r_step: an allowance that is just enough isn't","m1_runtime.c","return v>n ? v-n : 0;","return v>=n && n<1000 ? v-n+1 : v>n ? v-n : 0;"),
("r_step: a grant beyond 64 bits is cut","m1_runtime.c","if (n>(SIZE_MAX-d)/10) return SIZE_MAX;",""),
("s_report: one ground in the reserved values counts for none","m1_runtime.c","if (r.root_faults) { grounds+=r.root_faults; cause=r.found.cause; }","if (r.root_faults && r.found.kind!=RESERVED_ROOT) { grounds+=r.root_faults; cause=r.found.cause; }"),
("s_run: the selection's visit 0 is no ground","m1_runtime.c","!strcmp(o->select_visit,\"0\")","!strcmp(o->select_visit,\"00\")"),
("s_run: a run of a value with a number beyond its count","m1_runtime.c","if (by_length(e->number,e->count)>=0) {","if (by_length(e->number,e->count)>0) {"),
("r_exit: the stop at the limit of calls ends with exit 0","m1_runtime.c","if (deep) e.state=HOST; else\n#else","if (deep) { e.state=HOST; r->controlled=true; } else\n#else"),
("r_select: the number of an arm in place of its position","a1_analysis.h","return a1_release(r,f,from,false)?(int)k:-1;","return a1_release(r,f,from,false)?(int)(k<s->alternative?s->arms[k].number<paths?s->arms[k].number:k:k):-1;"),
]
C2=[c for c in j2.cases() if "deep" not in c[0] and "2^" not in c[0]]; C3=[c for c in j3.cases()]; C4=j4.cases(2,260); sys.argv=["x","5"]; C1=list(j1.combos())[::5]
REFUSED=("names with",); ALL=C2+[c for c in C3 if not c[0].startswith("names with")]+C1+C4
part=int(sys.argv[2]) if len(sys.argv)>2 else 0
def first(edits):
    n=0
    for a in range(0,len(ALL),64):
        o=joint.go(ALL[a:a+64],edits=edits,quiet=True); n+=64
        if o: return n,o
    return len(ALL),[]
if PART==9: print("without a fault:",len(ALL),"cases, different",len(first(())[1]),flush=True)
for name,f,a,b in (F[-1:] if PART==5 else F[3:][PART::3]):
    try: n,o=first([(f,a,b)]); print("seen after" if o else "NOT SEEN in",n,name,"|",o[0][0] if o else "",str(o[0][2])[:130] if o else "",flush=True)
    except (AssertionError,SystemExit) as e: print("NOT PLANTED",name,str(e)[:200],flush=True)
