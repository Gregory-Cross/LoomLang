"""20 actual Linux runtime source mutants, targeted E3 starts; compare whole record/exits and live cleanup."""
import panel,driver,json,collections,subprocess
from panel import q,tree,au,em,ref,folder,shim,live_ok,compare
def M(n,file,a,b,case='fail'):
 return n,file,a.encode(),b.encode(),case
F=[
 M('head tag ignored','a1_rules.h','b->tag.choice!=asked->choice || b->tag.number!=asked->number','b->tag.choice!=asked->choice','match'),
 M('empty payload ignored','a1_rules.h','(*at)->kind==A1_TUPLE && !(*at)->arity','(*at)->kind==A1_TUPLE || (*at)->kind==A1_NATURAL','empty'),
 M('rejected last head absent','a1_rules.h','n<k && !l->failed','n+1<k && !l->failed'),
 M('wrong failing definition','a1_rules.h','S(s->definition); P(",\\\"held\\\":[]}")','S("wrong"); P(",\\\"held\\\":[]}")'),
 M('reverse failure references','a1_rules.h','ref(l,f->cells[j].box); }','ref(l,f->cells[s->choice-1-j].box); }'),
 M('wrong selection word','a1_rules.h','?"matched":"unmatched"','?"matched":"matched"'),
 M('wrong terminal activation','a1_rules.h','t->holder=saved+j; t->activation=0;','t->holder=saved+j; t->activation=f->number;'),
 M('source not cleared','a1_rules.h','f->cells[j]=(cell){0};','/* wrong: source still live */'),
 M('wrong terminal ticket destination','a1_rules.h','t->holder=saved+j; t->activation=0;','t->holder=saved; t->activation=0;'),
 M('last ticket not moved','a1_rules.h','for (j=0;j<n;++j) {\n            saved[j]','for (j=0;j+1<n;++j) {\n            saved[j]'),
 M('terminal release omitted','m1_runtime.c','for (size_t j=r.failure_count;j-->0;)','for (size_t j=0;j-->0;)'),
 M('reverse projected failure vector','m1_records.c','const cell *c=r->failure+j;','const cell *c=r->failure+(r->failure_count-1-j);'),
 M('natural projection failure position absent','m1_records.c','P("{\\\"access\\\":\\\"natural-payload\\\"");\n    if (argument) { P(",\\\"failure_argument\\\":"); N(argument); }','P("{\\\"access\\\":\\\"natural-payload\\\"");'),
 M('compound projection failure position absent','m1_records.c','S(position?"construction-slot":"construction-header");\n    if (argument) { P(",\\\"failure_argument\\\":"); N(argument); }','S(position?"construction-slot":"construction-header");','compound'),
 M('manifest effect omitted','m1_records.c','if (possible) S("unmatched-call");','if (false) S("unmatched-call");'),
 M('manifest coverage always','m1_records.c','S(always?"all-variable-head":"coverage-unestablished");','S("all-variable-head");'),
 M('failure state mislabeled host','a1_rules.h','r->stop=FAILED_CALL; r->open=0;','r->stop=HOST; r->open=0;'),
 M('allocation fails','a1_rules.h','cell *saved=calloc(n,sizeof *saved);','cell *saved=NULL;'),
 M('failure line not sent','a1_rules.h','if (!a1_matched(r,f,i,k)) { free(saved); return -1; }','if (true) { free(saved); r->resource="record storage"; return -1; }'),
 M('projection held nonempty','m1_records.c','P("\\\"failure\\\":{\\\"held\\\":[],\\\"payload\\\":{\\\"arguments\\\":[");','P("\\\"failure\\\":{\\\"held\\\":[0],\\\"payload\\\":{\\\"arguments\\\":[");')
]
def main():
 docs={n:d for n,d in panel.stored('a3b-pair')}
 cases={'fail':docs['a-failure-after-two-rejected-heads-names-three-arguments'],'match':docs['a-head-tests-every-tag-below-the-first'],'compound':docs['a-failure-names-one-value-twice'],'empty':json.loads((tree/'compiler/m2/editions/E3/tests/documents/a-head-without-child-asks-for-the-empty-tuple.json').read_bytes())}
 c=collections.Counter()
 for n,f,a,b,k in F:
  d=cases[k];raw=(json.dumps(d,separators=(',',':'))+'\n').encode()
  try:
   exe,h=driver.build_bundle(au,raw,folder,shim,'a3b-pair',changed=(f,a,b));_,offer,_=em.prepare(raw,'ordinary');rc,data,err,ready,l=driver.native(exe,offer);rr,real,re=driver.reference(ref,raw,d,'ordinary')
   result='caught' if rc!=rr or data!=real or not live_ok(l,data,ready,rc) else 'survives';c[result]+=1;print(n,k,result,'exit',rc,rr,'record',compare(data,real),'clean',live_ok(l,data,ready,rc),flush=True)
  except subprocess.CalledProcessError as e:c['build refused']+=1;print(n,'build refused',e.returncode,flush=True)
  except Exception as e:c['not run']+=1;print(n,'NOT RUN',type(e).__name__,str(e)[:100],flush=True)
 print('counts',dict(c),flush=True)
if __name__=='__main__':main()
