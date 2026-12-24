import os,sys; sys.path[:0]=[os.environ['LOOM_SHIM'],os.environ['S']+'/my']
import both,run
d,_=run.chosen(4)
for name,plant in (("none",None),("the room isn't freed",("m1_runtime.c","    free(r->failure);\n","")),("room for one place too few",("a1_rules.h","r->failure=calloc(most,","r->failure=calloc(most-(most>1),"))):
    for k in range(3,60):
        d,bad=run.chosen(k)
        if bad: continue
        e=both.evaluated(d,"ordinary")
        if b'"failure":{"held"' in e[1].splitlines()[-1] and e[1].splitlines()[-1].count(b'"failure_argument":2'): break
    c=both.compiled(both.image(d,"production",plant),d,"ordinary",60); print(name,"start",k,"exit",c[0],[l for l in c[2].splitlines() if "SUMMARY" in l or "ERROR" in l][:2])
