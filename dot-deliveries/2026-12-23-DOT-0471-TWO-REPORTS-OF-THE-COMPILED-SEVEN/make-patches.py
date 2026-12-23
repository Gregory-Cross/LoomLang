import pathlib,difflib
q=pathlib.Path(__file__).resolve().parent.parent;d=q/'delivery';s=q/'source'
changes=[('repair-a.patch','compiler/m2/machine/calls.py','"written", str(len(roots)), str(len(grounds)), "3", *columns','"written", str(len(roots)), str(len(grounds)), a2_subject.edition_name(profile)[1:], *columns'),
('repair-b.patch','compiler/m2/runtime/a1_runtime.c','cancel:\n    if (primitive && e.box && !e.box->refs) discard(r,e.box);','''cancel:
#ifdef LOOM_A4
    /* This is the reached event, before unwinding the frame. A scheduled
       or controlled stop is not a build limit. Do not alter the record. */
    {
    const char *limit = r->resource ? r->resource :
        r->transport_stop ? "record transport" :
        e.state==HOST && !r->controlled && !r->planted_guard ? "memory guard" : NULL;
    if (!r->fault && limit)
        fprintf(stderr,"loom limit: %s; site=%s; visit=%llu\\n",
                limit,s->site,(unsigned long long)*v);
    }
#endif
    if (primitive && e.box && !e.box->refs) discard(r,e.box);''')]
for name,path,old,new in changes:
 a=(s/path).read_text();assert a.count(old)==1
 b=a.replace(old,new,1);(d/name).write_text(''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile='a/'+path,tofile='b/'+path)))
