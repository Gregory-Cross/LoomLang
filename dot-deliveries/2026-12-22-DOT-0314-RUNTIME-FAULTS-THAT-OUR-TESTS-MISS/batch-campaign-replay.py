"""Sequential batches under one real shared lock. Original runner helpers unchanged."""
import argparse,contextlib,json,re,resource,time
from pathlib import Path
import run as r
p=argparse.ArgumentParser();p.add_argument('mode',choices=['markers','singles','numeric']);p.add_argument('--numeric-selection',type=Path)
for k in ('public','work','delivery','prior','standins','lock'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args()
for k in vars(a):
 if isinstance(getattr(a,k),Path):setattr(a,k,getattr(a,k).resolve())
resource.setrlimit(resource.RLIMIT_AS,(r.MEM,r.MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(r.CAP+1,r.CAP+1));original=r.locked;held=None
@contextlib.contextmanager
def same_lock(path):
 global held
 if held is not None:
  assert path.resolve()==held;yield
 else:
  with original(path):
   held=path.resolve()
   try:yield
   finally:held=None
r.locked=same_lock
builder=r.Builder(a);base=r.rows(a.work/'baseline.jsonl');base_by={(x['id'],x['observer']):x for x in base};assert len(base)==len(base_by);refrows={(x['id'],x['observer']):x for x in r.rows(a.work/'reference.jsonl')};mark=r.rows(a.work/'markers.jsonl');tokens={('"'+f['new']+'":').encode():('"'+f['old']+'":').encode() for f in builder.keys};token_ids={('"'+f['new']+'":').encode():f['id'] for f in builder.keys};pattern=re.compile(b'|'.join(re.escape(k) for k in tokens))
# N03 explicitly omitted on grounds frozen before all numeric runs; N16 is safe replacement.
safe=r.load(a.delivery/'SAFE-NUMERIC-R1.json');nums=[f for f in builder.faults if f['kind']=='pure-record-number' and f['id'] not in safe['not_run']]+[safe['replacement']];builder.by.update({f['id']:f for f in nums})

def marker_task(x):
 id,ob=x['id'],x['observer']
 if not x['complete']:return dict(id=id,observer=ob,status='baseline-incomplete',notices={})
 image,build=builder.build(x['bundle'],'markers')
 if image is None:return dict(id=id,observer=ob,status='build-error',detail=build,notices={})
 offer=(a.work/'offers'/(id+'-'+ob+'.json')).read_bytes();run,data,err=r.child(a,image,offer);r.capture_file(a,'marker-raw',id,ob,data,err);old=(a.work/'baseline-raw'/(id+'-'+ob+'.jsonl')).read_bytes();oe=(a.work/'baseline-raw'/(id+'-'+ob+'.err')).read_bytes();rev=pattern.sub(lambda m:tokens[m[0]],data)
 valid=(run['exit']==x['run']['exit'] and run['ready'] and run['error'] is None and rev==old and err==oe and not pattern.search(old));vis={}
 if valid:
  for i,line in enumerate(data.splitlines(),1):
   for m in pattern.finditer(line):vis.setdefault(token_ids[m[0]],i)
 return dict(id=id,observer=ob,status='validated' if valid else 'reversal-mismatch',run=run,build=build,notices=vis,first_reverse_difference=r.first_diff(old,rev))

def single_task(f):
 mid=f['id'];available=[x for x in base if x['complete']];assert available
 witnesses=[x for x in mark if x['status']=='validated' and mid in x['notices']];agreed=[x for x in witnesses if refrows.get((x['id'],x['observer']),{}).get('exact_agreement')];chosen=(agreed or witnesses)[0] if witnesses else None
 baseline=base_by[chosen['id'],chosen['observer']] if chosen else available[0];image,build=builder.build(baseline['bundle'],mid);result=dict(mutation=mid,build=build,witness=None,status='built-not-run-no-observed-witness' if image else 'build-error')
 if image is not None and chosen:
  id,ob=chosen['id'],chosen['observer'];off=(a.work/'offers'/(id+'-'+ob+'.json')).read_bytes();run,data,err=r.child(a,image,off);old=(a.work/'baseline-raw'/(id+'-'+ob+'.jsonl')).read_bytes();combined=(a.work/'marker-raw'/(id+'-'+ob+'.jsonl')).read_bytes();target=('"'+f['new']+'":').encode();pred=pattern.sub(lambda m:m[0] if m[0]==target else tokens[m[0]],combined);expected_err=(a.work/'baseline-raw'/(id+'-'+ob+'.err')).read_bytes();ok=run['error'] is None and run['exit']==baseline['run']['exit'] and run['ready'] and data==pred and data!=old and err==expected_err
  result.update(status='verified' if ok else 'single-mismatch',witness=dict(id=id,observer=ob,reference_agreed=bool(agreed),first_difference_line=r.first_diff(old,data),predicted_sha256=r.sha(pred),actual=run))
 return result

def numeric_task(item):
 f,x=item;mid=f['id'];id,ob=x['id'],x['observer']
 if not x['complete']:return dict(mutation=mid,id=id,observer=ob,status='baseline-incomplete')
 image,build=builder.build(x['bundle'],mid)
 if image is None:return dict(mutation=mid,id=id,observer=ob,status='build-error',build=build)
 off=(a.work/'offers'/(id+'-'+ob+'.json')).read_bytes();run,data,err=r.child(a,image,off);old=(a.work/'baseline-raw'/(id+'-'+ob+'.jsonl')).read_bytes();oe=(a.work/'baseline-raw'/(id+'-'+ob+'.err')).read_bytes();ok=run['error'] is None and run['exit']==x['run']['exit'] and run['ready'] and err==oe
 return dict(mutation=mid,id=id,observer=ob,status='noticed' if ok and data!=old else 'unchanged' if ok else 'unknown',run=run,first_difference_line=r.first_diff(old,data),build_sha=build['image_sha256'])

dst=a.work/(a.mode+'.jsonl');prev=r.rows(dst)
if a.mode=='markers':
 key=lambda x:(x['id'],x['observer']);done={key(x) for x in prev};todo=[x for x in base if key(x) not in done];task=marker_task
elif a.mode=='singles':
 done={x['mutation'] for x in prev};todo=[f for f in builder.keys if f['id'] not in done];task=single_task
else:
 done={(x['mutation'],x['id'],x['observer']) for x in prev};todo=[(f,x) for f in nums for x in base if (f['id'],x['id'],x['observer']) not in done];task=numeric_task
 # Before broad numeric cross-matrix, one source-relevant healthy witness per safe fault.
 # No mutation observation used to select any candidate; exact same todo afterwards.
 priorities=[];seen_priority=set()
 selectors={'N01':b'9','N04':b'"digit":','N05':b'"digit":','N06':b'"natural_add_price":','N07':b'"natural_add_price":','N08':b'"natural_add_price":','N09':b'"natural_add_price":','N10':b'"natural_add_price":','N11':b'"natural_add_price":','N12':b'"committed_prefix_after":','N13':b'"event_debit":[1,0]','N14':b'"selected_debit":[1,0]','N15':b'"pair":[1,0]','N16':b'"event_debit":'}
 for f in nums:
  candidates=[(q,x) for q,x in todo if q['id']==f['id'] and x['complete'] and refrows.get((x['id'],x['observer']),{}).get('exact_agreement')]
  good=[(q,x) for q,x in candidates if selectors[f['id']] in (a.work/'baseline-raw'/(x['id']+'-'+x['observer']+'.jsonl')).read_bytes()]
  if good or candidates:
   q,x=min(good or candidates,key=lambda z:(z[1]['run']['bytes'],z[1]['id'],z[1]['observer']));priorities.append((q,x));seen_priority.add((q['id'],x['id'],x['observer']))
 # Lower-bound-guided same-matrix comparison: the key+generated cover is a frozen 17-doc minimum.
 chosen={x for x in r.load(a.delivery/'KEY-GENERATED-COVER.json')['selected']}; assert len(chosen)==17
 extra=r.load(a.work/'N15-EXTRA.json') if (a.work/'N15-EXTRA.json').exists() else None
 extra_key=(extra['mutation'],extra['id'],extra['observer']) if extra else None
 # Previous priority cells are already in `done`; keep any still pending.
 rest=[(q,x) for q,x in todo if (q['id'],x['id'],x['observer']) not in seen_priority and (q['id'],x['id'],x['observer'])!=extra_key]
 pr=[(q,x) for q,x in priorities if (q['id'],x['id'],x['observer'])!=extra_key]
 todo=pr+[(q,x) for q,x in rest if x['id'] in chosen]+[(q,x) for q,x in rest if x['id'] not in chosen]
assert len(done)==len(prev)
if a.mode=='numeric' and a.numeric_selection is not None:
 wanted={(q['mutation'],q['id'],q['observer']) for q in r.load(a.numeric_selection)}
 todo=[(f,x) for f,x in todo if (f['id'],x['id'],x['observer']) in wanted]
i=0
with dst.open('a') as out:
 while i<len(todo):
  with same_lock(a.lock):
   start=time.monotonic();n=0
   while i<len(todo) and n<180 and time.monotonic()-start<4.5:
    item_start=time.monotonic();result=task(todo[i]);out.write(r.jline(result));out.flush();n+=1;i+=1
    if time.monotonic()-item_start>=2 or result['status'] in ('unknown','build-error','single-mismatch','reversal-mismatch'):break
   print(a.mode,'batch',n,'active',round(time.monotonic()-start,4),'remaining',len(todo)-i,flush=True)
print(a.mode,'total',len(r.rows(dst)),flush=True)
