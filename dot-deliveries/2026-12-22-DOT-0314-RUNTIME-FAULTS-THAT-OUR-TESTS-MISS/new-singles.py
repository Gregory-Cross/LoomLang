"""Direct two previously unobserved safe key variants on the frozen new input, retain original single rows."""
import argparse,json,re,resource
from pathlib import Path
import run as r
p=argparse.ArgumentParser()
for k in ('public','work','delivery','prior','standins','lock'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args()
for k in vars(a):setattr(a,k,getattr(a,k).resolve())
resource.setrlimit(resource.RLIMIT_AS,(r.MEM,r.MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(r.CAP+1,r.CAP+1));b=r.Builder(a);base={(x['id'],x['observer']):x for x in r.rows(a.work/'baseline.jsonl')};refs={(x['id'],x['observer']):x for x in r.rows(a.work/'reference.jsonl')};mark={(x['id'],x['observer']):x for x in r.rows(a.work/'markers.jsonl')};tokens={('"'+f['new']+'":').encode():('"'+f['old']+'":').encode() for f in b.keys};pattern=re.compile(b'|'.join(re.escape(k) for k in tokens));id='NEW-tuple-subject';out=[]
# Check the hand-predicted unchanged result and exact accounting, independent of marker.
checks=[]
for ob in r.OBS:
 old=base.get((id,ob));p=a.work/'baseline-raw'/(id+'-'+ob+'.jsonl');ok=False;observation=None
 if old and old['complete']:
  z=[json.loads(l) for l in p.read_bytes().splitlines()];events=[x for x in z if x['kind']=='private-event'];matches=[x for x in z if x.get('transition')=='analysis-select'];proj=z[-1]['projection'];observation={'paid':events[-1]['committed_pair'],'count':events[-1]['committed_prefix_after'],'result':proj.get('result'),'subject_header':matches[0].get('subject_header') if len(matches)==1 else None,'linked':[[*proj['selected_debit']],[*proj['available']]] if 'selected_debit' in proj else None};ok=observation['paid']==[2,0] and observation['count']==2 and observation['result']=='option.0(⟨⟩)' and observation['subject_header']=={'arity':0,'kind':'tuple'} and (ob=='ordinary' or observation['linked']==[[1,0],[1,0]])
 checks.append(dict(observer=ob,prediction_match=ok,observed=observation,reference_agreed=refs.get((id,ob),{}).get('exact_agreement',False)))
for mid in ('K034','K070'):
 f=b.by[mid];chosen=next((o for o in r.OBS if refs.get((id,o),{}).get('exact_agreement') and mid in mark.get((id,o),{}).get('notices',{})),None)
 if chosen is None:out.append(dict(mutation=mid,status='NOT RUN',reason='no eligible new marker witness'));continue
 baseline=base[id,chosen];exe,build=b.build(baseline['bundle'],mid)
 if exe is None:out.append(dict(mutation=mid,status='build-error',build=build));continue
 off=(a.work/'offers'/(id+'-'+chosen+'.json')).read_bytes();run,data,err=r.child(a,exe,off);old=(a.work/'baseline-raw'/(id+'-'+chosen+'.jsonl')).read_bytes();combined=(a.work/'marker-raw'/(id+'-'+chosen+'.jsonl')).read_bytes();target=('"'+f['new']+'":').encode();pred=pattern.sub(lambda m:m[0] if m[0]==target else tokens[m[0]],combined);oe=(a.work/'baseline-raw'/(id+'-'+chosen+'.err')).read_bytes();ok=run['error'] is None and run['exit']==baseline['run']['exit'] and run['ready'] and data==pred and data!=old and err==oe
 out.append(dict(mutation=mid,build=build,status='verified' if ok else 'single-mismatch',witness=dict(id=id,observer=chosen,reference_agreed=True,first_difference_line=r.first_diff(old,data),predicted_sha256=r.sha(pred),actual=run)))
r.dump(a.work/'NEW-CHECK.json',checks);r.dump(a.work/'SINGLES-NEW.json',out);print(checks,[x['status'] for x in out])
