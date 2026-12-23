from pathlib import Path
import difflib,hashlib,json
q=Path(__file__).resolve().parents[1]; r=q/'source/compiler/m2/runtime'; old={}
def edit(f,a,b):
 p=r/f;s=p.read_text();old.setdefault(f,s);assert s.count(a)==1,(f,a,s.count(a));p.write_text(s.replace(a,b))
edit('a1.h','typedef struct { char *data; size_t length,capacity; bool failed;', '''#ifdef LOOM_A4
typedef enum { A4_LIMIT_NONE,A4_LIMIT_QUOTE,A4_LIMIT_ACCOUNT,A4_LIMIT_WIDTH,A4_LIMIT_RECORD,A4_LIMIT_DIVISION } a4_limit_kind;
typedef struct { a4_limit_kind kind; const char *site; uint64_t visit; } a4_limit_note;
static inline void a4_note(a4_limit_note *n,a4_limit_kind k,const char *site,uint64_t visit) {
    if (n && !n->kind) *n=(a4_limit_note){k,site,visit};
}
#endif
typedef struct { char *data; size_t length,capacity; bool failed;
#ifdef LOOM_A4
    a4_limit_note *limit_note;
    const char *limit_site;
    uint64_t limit_visit;
#endif''')
edit('a1.h','    block *standing;', '    a4_limit_note first_limit;\n    block *standing;')
# macros after run complete
edit('a1.h','} run;\n#ifdef LOOM_A4','''} run;
#ifdef LOOM_A4
#define A4_NOTE(r,i,k) do { if ((r)->im->edition==4) a4_note(&(r)->first_limit,(k),(r)->im->nodes[i].site,(r)->im->visits[i]); } while (0)
#define A4_LINE(r,l,i,v) do { if ((r)->im->edition==4) { (l)->limit_note=&(r)->first_limit; (l)->limit_site=(r)->im->nodes[i].site; (l)->limit_visit=(v); } } while (0)
#else
#define A4_NOTE(r,i,k) ((void)0)
#define A4_LINE(r,l,i,v) ((void)0)
#endif
#ifdef LOOM_A4''')
edit('a1_records.c','if (l->limit && n > l->limit - l->length) { l->over = l->failed = true; return; }','''if (l->limit && n > l->limit - l->length) {
#ifdef LOOM_A4
        a4_note(l->limit_note,A4_LIMIT_RECORD,l->limit_site,l->limit_visit);
#endif
        l->over = l->failed = true; return; }''')
edit('a1_records.c','    l->limit=A1_RECORD_BYTES;\n#endif\n    P("{\\"activation', '    l->limit=A1_RECORD_BYTES;\n    A4_LINE(r,l,e->i,r->im->visits[e->i]);\n#endif\n    P("{\\"activation')
edit('a1_analysis.h','    A1_WATCH(l,r,kind);','    A4_LINE(r,l,q->site,q->visit);\n    A1_WATCH(l,r,kind);')
edit('a1_rules.h','    A1_WATCH(l,r,kind);','    A4_LINE(r,l,i,r->im->visits[i]);\n    A1_WATCH(l,r,kind);')
# instrument explicit sites, retain return/resource/fault path
for f in ['a1_runtime.c','a4_event.h']:
 p=r/f;s=p.read_text();old.setdefault(f,s)
 for reason,k in [('quote capacity','QUOTE'),('account capacity','ACCOUNT'),('stage size','WIDTH')]:
  s=s.replace('return fail(r,"'+reason+'");','{ A4_NOTE(r,e->i,A4_LIMIT_'+k+'); return fail(r,"'+reason+'"); }')
 s=s.replace('{ fail(r,"account capacity"); goto cancel; }','{ A4_NOTE(r,i,A4_LIMIT_ACCOUNT); fail(r,"account capacity"); goto cancel; }')
 for reason,k in [('quote capacity','QUOTE'),('account capacity','ACCOUNT'),('division buffer','DIVISION')]:
  s=s.replace('r->resource="'+reason+'"; return false;', 'A4_NOTE(r,e->i,A4_LIMIT_'+k+'); r->resource="'+reason+'"; return false;')
 if f=='a4_event.h':s=s.replace('r->resource="record bytes"; return false;', 'A4_NOTE(r,e->i,A4_LIMIT_RECORD); r->resource="record bytes"; return false;')
 if f=='a1_runtime.c':
  s=s.replace('    *why=r.fault;\n    return status;', '''#ifdef LOOM_A4
    if (r.first_limit.kind) {
        static const char *const names[]={"","quote capacity","account capacity","number width","record bytes","division buffer"};
        fprintf(stderr,"loom limit: %s at %s visit %llu\\n",names[r.first_limit.kind],r.first_limit.site,(unsigned long long)r.first_limit.visit);
    }
#endif
    *why=r.fault;
    return status;''')
 p.write_text(s)
patch=''; post=[]
for f,s in old.items():
 p=r/f;path='compiler/m2/runtime/'+f
 patch+=''.join(difflib.unified_diff(s.splitlines(True),p.read_text().splitlines(True),'a/'+path,'b/'+path))
 post.append(dict(path=path,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(q/'delivery/limit.patch').write_text(patch)
(q/'delivery/CHANGED.json').write_text(json.dumps(post,indent=2)+'\n')
