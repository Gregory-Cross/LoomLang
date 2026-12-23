"""Verify exact hand-predicted new tuple analysis fields from captured unchanged baseline (read-only)."""
import argparse,json,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();W=a.work;R={(x['id'],x['observer']):x for x in map(json.loads,(W/'reference.jsonl').read_bytes().splitlines())};M={(x['id'],x['observer']):x for x in map(json.loads,(W/'markers.jsonl').read_bytes().splitlines())};X=[];id='NEW-tuple-subject'
for observer in ('ordinary','linked-exact'):
 raw=(W/'baseline-raw'/(id+'-'+observer+'.jsonl')).read_bytes();z=list(map(json.loads,raw.splitlines()));e=[x for x in z if x['kind']=='private-event'];subject=[x for x in z if x.get('transition')=='analysis-select'][0];pr=z[-1]['projection'];o={'paid':e[-1]['committed_pair'],'count':e[-1]['committed_prefix_after'],'result':pr['result'],'subject_header':subject['subject_header'],'linked':[pr['selected_debit'],pr['available']] if observer=='linked-exact' else None,'selection':subject['selection']};ok=o['paid']==[2,0] and o['count']==2 and o['result']=='option.0(⟨⟩)' and o['subject_header']=={'arity':0,'kind':'tuple'} and (observer=='ordinary' or o['linked']==[[1,0],[1,0]]) and o['selection']['kind']=='Q-CaseNone';assert ok and R[id,observer]['exact_agreement']
 X.append({'observer':observer,'hand_match':ok,'reference_agreed':True,'actual':o,'stdout_sha256':hashlib.sha256(raw).hexdigest(),'marker_lines':{k:M[id,observer]['notices'][k] for k in ('K034','K070')}})
print(json.dumps(X,indent=2,ensure_ascii=False))
