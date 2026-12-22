"""Specified desk predictions only: map the supplied finite B-case table to E3-d/e shapes.
No input mutations, admission engine, or actual evaluator capture."""
import json,hashlib
from pathlib import Path
src=Path('../inputs/compiler/m2/editions/E3')
def encode(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n'
def hash_bytes(b):return hashlib.sha256(b).hexdigest()
def loc(kind,**kw):return dict(kind=kind,**kw)
def predicted_report(i,o):
 c=o['context'];f=o['program']['definitions'];category='configuration' if i<=3 else 'profile' if i>=25 else 'admission'; extras={}
 if i==1:cause='missing-required-grant';l=loc('export',export=c['export'])
 elif 2<=i<=4:
  cause=['visit-zero','unknown-occurrence','structural-selection'][i-2];l=loc('selection',selection=o['selection'])
 elif i==5:cause='unadmitted-handle';l=loc('handle',admission_map=c['admission_map'],offered=o['offered'])
 elif i in (6,7):
  cause='built-in-choice-redeclared' if i==6 else 'duplicate-choice-declaration';l=loc('declaration',declaration_position=1);extras=dict(choice=o['declarations'][1][0])
 elif 8<=i<=13:
  cause='choice-descriptor-outside-program' if i<=10 else 'root-case-number-out-of-range'
  b=o['pool']['bad']; extras=dict(alternative=b[3],catalogue_reference='bad',choice=b[1],count=b[2],path=['outer','bad'])
  k=(i-8)%3
  if k==0:l=loc('input',handle=o['offered'][0],reference=o['admissions'][o['offered'][0]])
  if k==1:l=loc('literal',definition='d',occurrence='n0',reference=f['d']['sites']['n0'][1],site='d.n0')
  if k==2:l=loc('builtin',reference='outer')
 elif i in (14,15):
  n=f['d']['sites']['n0'];cause='undeclared-choice' if i==14 else 'case-number-out-of-range';l=loc('constructor',definition='d',occurrence='n0');extras=dict(choice=n[1],alternative=n[2]);extras.update(count=dict(o['declarations'])[n[1]]) if i==15 else None
 elif 16<=i<=19:
  cause=['undeclared-analysis-choice','duplicate-branch-number','branch-number-out-of-range','incomplete-case-coverage'][i-16];l=loc('occurrence',definition='d',occurrence='n0')
  if i==16:extras=dict(choice='z')
  if i in (17,18):extras=dict(choice='a',count=2,position=1 if i==17 else 0,alternative=1 if i==17 else 2)
 elif i==20:cause='empty-rule-definition';l=loc('definition',definition='f')
 elif i==21:
  cause='rule-head-arity';l=loc('rule-head',definition='f',rule=0);extras=dict(expected=1,observed=2)
 elif 22<=i<=24:
  cause=['duplicate-pattern-variable','undeclared-pattern-choice','pattern-alternative-out-of-range'][i-22]
  l=loc('rule-head',definition='f',rule=0,parameter_position=2 if i==22 else 1,payload_depth=1 if i==22 else 0)
  extras=dict(variable='x') if i==22 else dict(choice='z') if i==23 else dict(choice='a',alternative=2,count=2)
 else:
  cause='missing-operation-row';l=loc('occurrence',definition='d',occurrence='n0') if i==25 else loc('definition',definition='f')
  extras=dict(profile=c['descriptors']['profile'],operation='analysis' if i==25 else 'rule-selection')
 return dict(category=category,cause=cause,detail=cause,locus=l,phase='pre-entry',subject=dict(kind='program',program=c['program']),**extras)

def predicted_stop(i,o):
 s=o['context']['schedule'];d,n,v=s['selection'];after=s['after']
 # Entry and each literal are one work. Plain/ruled call 1,0.
 # Add(0,0) widths=1 and p=bits(8)=4, W=2+6+16, C=1.
 # One pooled empty tuple payload h=1; tuple pair = (1+1+1,1+1).
 prefix,paid,q=(3,[3,0],[2+6+16,1]) if 7<=i<=9 else (2,[2,0],[1+1+1,2]) if i>=10 else (2,[2,0],[1,0])
 if after=='commit':prefix+=1;paid=[paid[j]+q[j] for j in range(2)]
 stop=dict(after=after,cause=s['cause'],phase='HostStop',site=d+'.'+n,definition=d,occurrence=n,visit=v,committed_prefix=prefix,committed_pair=paid,outstanding_at_stop=q if after=='hold' else [0,0])
 if after!='before-quote':stop['scheduled_stage']='after_full_hold' if after=='hold' else 'after_commit'
 proj=dict(available=[o['grant'][k]-paid[j] for j,k in enumerate(['W','C'])],later_readable_state={},public_actions=[],selected_debit=q if after=='commit' else [0,0],stop=dict(cause=s['cause']))
 line=encode(dict(batch=o['batch'],kind='public-projection',observer='linked-exact',private_projection_accesses=[],projection=proj,start=o['start']))
 return dict(terminal_stop=stop,terminal_keys=['commit','stop'] if after=='commit' else ['stop'],full_hold_released=[q] if after=='hold' else [],rule_selection_lines=0,expected_projection_line=line)
def main():
 rows=[];x=json.loads((src/'byte-cases.json').read_bytes())
 assert x['status']=='INFERENCE desk trials only, not streams'
 descriptor=(src/'descriptor.json').read_bytes();ds=hash_bytes(descriptor)
 print('descriptor bound',ds==x['descriptor_sha256'],'sorted compact canonical',descriptor==encode(json.loads(descriptor)).encode(),ds)
 for i,r in enumerate(x['reports'],1):
  o=r['offer'];a=encode(dict(batch=o['batch'],kind='pre-entry',observer=r['observer'],report=predicted_report(i,o),start=o['start']))
  rows.append(dict(case=o['start'],matches=a==r['expected_line'],predicted_line=a,prediction_sha256=hash_bytes(a.encode()),sealed_sha256=hash_bytes(r['expected_line'].encode()),exit_prediction=0,exit_matches=r['exit']==0))
 for i,r in enumerate(x['interruptions'],1):
  o=r['offer'];p=predicted_stop(i,o);matched={k:p[k]==r[k] for k in p}
  rows.append(dict(case=o['start'],matches=all(matched.values()),member_matches=matched,predicted=p))
 Path('BYTE-CHECKS.jsonl').write_text(''.join(encode(r) for r in rows))
 for r in rows:
  if not r['matches']:print('MISMATCH',r['case'],r)
 print('report predictions match',sum(r['matches'] for r in rows[:26]),'/26; stop predictions match',sum(r['matches'] for r in rows[26:]),'/12')
if __name__=='__main__':main()
