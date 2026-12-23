import pathlib,re,difflib
q=pathlib.Path(__file__).resolve().parent.parent;s=q/'source/compiler/m2/runtime';d=q/'delivery'
orig={p.name:p.read_text() for p in s.iterdir() if p.is_file()}
def change(n,f):
 p=s/n;p.write_text(f(p.read_text()))
change('a1.h',lambda t:t.replace('const char *resource,*cause;','const char *resource,*cause;\n    const char *first_limit,*limit_site,*diagnostic_site;\n    uint64_t limit_visit,diagnostic_visit;').replace('} run;','''} run;
/* Diagnostic metadata only. Borrow immutable image or static strings. */
static inline void note_limit(run *r,const char *why,const char *site,uint64_t visit) {
    if (!r->first_limit) {
        r->first_limit=why; r->limit_site=site; r->limit_visit=visit;
    }
}
static inline void current_limit(run *r,const char *why) {
    note_limit(r,why,r->diagnostic_site?r->diagnostic_site:"start",r->diagnostic_visit);
}
static inline void resource_limit(run *r,const char *why) {
    current_limit(r,why); r->resource=why;
}'''))
def resources(t):
 t=re.sub(r'r->resource=("[^"]+");',r'resource_limit(r,\1);',t)
 return re.sub(r'r\.resource=("[^"]+");',r'resource_limit(&r,\1);',t)
def runtime(t):
 t=resources(t)
 t=t.replace('static bool fail(run *r,const char *why) { r->fault=why; return false; }','''static bool fail(run *r,const char *why) {
    if (!strcmp(why,"quote capacity") || !strcmp(why,"account capacity") ||
        !strcmp(why,"ticket table") || !strcmp(why,"argument set table") ||
        !strcmp(why,"argument set width") || !strcmp(why,"open subject table") ||
        !strcmp(why,"retain overflow") || !strcmp(why,"activation") ||
        !strcmp(why,"site visit") || !strcmp(why,"analysis visit"))
        current_limit(r,why);
    r->fault=why; return false;
}''')
 t=t.replace('size_t k=im->nodes[site].arity;','size_t k=im->nodes[site].arity;\n    r->diagnostic_site=im->nodes[site].site; r->diagnostic_visit=im->visits[site]+1;')
 t=t.replace('uint64_t *v=r->im->visits+FIRST(r->im,i);\n    if (*v==A1_LIMIT)', 'uint64_t *v=r->im->visits+FIRST(r->im,i);\n    r->diagnostic_site=s->site; r->diagnostic_visit=*v==A1_LIMIT?*v:*v+1;\n    if (*v==A1_LIMIT)')
 t=t.replace('if (deep) { e.state=HOST; r->controlled=true; }','if (deep) { if (!STOPPED(&e)) current_limit(r,"stack guard"); e.state=HOST; r->controlled=true; }')
 t=t.replace('e.state=HOST;\n#ifdef LOOM_A3\n            e.cause=memory_guard;', 'current_limit(r,"record storage"); e.state=HOST;\n#ifdef LOOM_A3\n            e.cause=memory_guard;')
 t=t.replace('if (e.state==HOST) {\n        if (e.box', 'if (e.state==HOST) {\n        if (!r->controlled && !r->planted_guard) current_limit(r,"memory guard");\n        if (e.box')
 t=t.replace('*why=r.fault;\n    return status;', '''if (r.first_limit)
        fprintf(stderr,"loom limit: %s; site=%s; visit=%llu\\n",
                r.first_limit,r.limit_site,(unsigned long long)r.limit_visit);
    *why=r.fault;
    return status;''')
 return t
change('a1_runtime.c',runtime)
change('a4_event.h',lambda t:resources(t).replace('e->state=HOST; return true;', 'current_limit(r,"memory guard"); e->state=HOST; return true;'))
def records(t):
 t=resources(t).replace('static bool finish_line(run *r,line *l,const char *reason) {','static bool finish_line(run *r,line *l,const char *reason,const char *site,uint64_t visit) {')
 t=t.replace('if (!l->failed) ++r->published;','if (l->failed && !r->fault) note_limit(r,reason,site,visit);\n    if (!l->failed) ++r->published;')
 # all remaining own calls report/projection not an event
 t=t.replace('finish_line(r,l,"record storage")','finish_line(r,l,"record storage","start",0)',2)
 t=t.replace('finish_line(r,l,"record storage")','finish_line(r,l,"record storage","projection",0)').replace('finish_line(r,l,"reader storage")','finish_line(r,l,"reader storage","projection",0)')
 t=t.replace('resource_limit(r,"reader storage"); return false;', 'note_limit(r,"reader storage","projection",0); r->resource="reader storage"; return false;')
 return t
change('a1_records.c',records)
change('a1_analysis.h',lambda t:t.replace('finish_line(r,l,"record storage")','finish_line(r,l,"record storage",s->site,q->visit)').replace('if (r->open==r->im->subject_count)','r->diagnostic_site=r->im->nodes[i].site; r->diagnostic_visit=*v==A1_LIMIT?*v:*v+1;\n    if (r->open==r->im->subject_count)').replace('const ticket *t=owner(r,f,f->cells+from,from,"select");','r->diagnostic_site=s->site; r->diagnostic_visit=q->visit;\n    const ticket *t=owner(r,f,f->cells+from,from,"select");'))
change('a1_case.h',lambda t:t.replace('finish_line(r,l,"record storage")','finish_line(r,l,"record storage",s->site,0)'))
change('a1_rules.h',lambda t:t.replace('finish_line(r,l,"record storage")','finish_line(r,l,"record storage",p->site,r->im->visits[i])'))
out=[]
for n,b in orig.items():
 a=(s/n).read_text()
 if a!=b:out+=difflib.unified_diff(b.splitlines(True),a.splitlines(True),fromfile='a/compiler/m2/runtime/'+n,tofile='b/compiler/m2/runtime/'+n)
(d/'repair-b-replacement.patch').write_text(''.join(out))
