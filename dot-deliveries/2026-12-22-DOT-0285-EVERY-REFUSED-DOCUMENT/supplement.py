from generate import base,makecase,rooted,helper,analysis,eset,sites,defs,encode,add,one,pre,multi,control,cases
from pathlib import Path
import json,copy,hashlib
from checker import check
start=len(cases)
d=base();d['grant'].pop('C');d['declarations']={'order':3};multi('double-24','Q20,Q23',d,['missing-required-grant','built-in-choice-redeclared'])
d=helper([['var','q']]);d['offered']=['z'];multi('double-25','Q22,Q26',d,['missing-operation-row','unadmitted-handle'])
d=base();d['declarations']=[['a',2],['a',2]];d['selection']=['d','entry',0];multi('double-26','Q21,Q23',d,['duplicate-choice-declaration','visit-zero'])
d=base();d=dict(reversed(list(d.items())));control('object-order-preserved','Q02',d,'Object order is retained, not sorted input; no required member ordering stated.')
d=makecase('a',0);d['declarations']={'a':0};h=copy.deepcopy(d);h['declarations']={'a':1};pre('zero-count-constructor','Q25',d,'case-number-out-of-range',h)
d=rooted('option',2,2);d['pool']['wrap']=['case','truth',2,0,'c'];d['admissions']['h']='wrap';pre('nested-fault-below-valid-wrapper','Q24',d,'root-case-number-out-of-range',rooted())
d=rooted('a',0,0);d['declarations']=[['a',1],['a',1]];multi('ambiguous-count-but-stored-range','Q23–Q24',d,['duplicate-choice-declaration','root-case-number-out-of-range'])
d=analysis('a',(),None);d['declarations']={'a':0};pre('zero-count-analysis-covered','Q26–Q27',d,'missing-operation-row')
# Spell out source-specific symbolic boundary results (no actual oversized input).
bounds=[
 ('container-openers','PI18',64,'reader otherwise legal','reader tool error'),
 ('stdin declared bytes','PI10',8000000,'header numeral legal','header numeral tool error'),
 ('framed image bytes including LF','E3 11',8000000,'frame boundary legal','incomplete if next after max payload is non-LF; trailing data void if LF already ended frame'),
 ('offered/literal visit count','descriptor A04 36',100000,'walk within','walk tool error'),
 ('reserved fresh-label count','descriptor A04 36',100000,'walk within','walk tool error'),
 ('reserved path-ground count','descriptor A04 36',100000,'walk within','walk tool error'),
]
b=[dict(bound=k,source=s,at=n,above=n+1,expected_at=x,expected_above=y,standing='symbolic source prediction only') for k,s,n,x,y in bounds]
Path('LIMITS.json').write_text(json.dumps(b,indent=2)+'\n')
rows=cases[start:];p=Path('SUPPLEMENT.jsonl')
p.write_text(''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in rows))
Path('SUPPLEMENT.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n')
if __name__=='__main__':
 out=[]
 for r in rows:
  got=list(check(bytes.fromhex(r['bad_hex']),r['observer'],r['frame']));good=list(check(bytes.fromhex(r['healthy_hex']),r['observer'],r['frame']))
  assert got==r['expected'] and good==r['healthy_expected'],(r['name'],got,good)
  out.append(dict(name=r['name'],observed=got,healthy=good))
 Path('SUPPLEMENT-ANSWERS.jsonl').write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in out))
 assert all(r['above']==r['at']+1 for r in b)
 print('Supplement:',len(out),'pairs; six symbolic bound labels (not execution).')
