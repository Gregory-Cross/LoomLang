import panel as p
def run():
 rows=[]
 for label,k,W in [(v,k,W)for v in ('yes','no') for k in ('three','c1') for W in (2,3)]:
  d=p.doc('typed-mistake',k,W,0);d['start']=f'min-{label}-{k}-{W}'
  d['program']['definitions']={'d':p.plain({'a':['case_of','s','cert',[],'fallback'],'s':['local','d.p'],'fallback':['literal',label]})}
  for observer in ('ordinary','linked-exact'):
   for whole,engine in ((False,p.typed),(True,p.universal)):
    out,raw=p.actual(engine,d,observer)
    should_run=whole or k=='c1'
    expected_stop=should_run and W<3
    result=None if expected_stop else (p.T if label=='yes' else p.F) if should_run else p.N
    expectedW=3 if should_run and W>=3 else 2
    assert (out['result'],out['stop'],out['W'],out['C'])==(result,'work' if expected_stop else None,expectedW,0),(d,out)
    rows.append({'start':d,'observer':observer,'policy':'universal' if whole else 'typed','expected':[result,'work' if expected_stop else None,expectedW,0],'actual':out})
 for ob in ('ordinary','linked-exact'):
  d=p.doc('typed-mistake','three',3,0);d['start']='incomplete'
  d['program']['definitions']={'d':p.plain({'a':['case_of','s','cert',[],None],'s':['local','d.p']})}
  for name,e in (('typed',p.typed),('universal',p.universal)):
   rc,raw=e.evaluate(p.canonical(d),ob);lines=[p.json.loads(s) for s in raw.splitlines()]
   assert rc==0 and len(lines)==1 and lines[0]['kind']=='pre-entry' and lines[0]['report']['cause']=='incomplete-case-coverage'
   rows.append({'start':d,'observer':ob,'policy':name,'expected':'incomplete-case-coverage','actual':lines[0],'exit':rc})
 (p.root/'SUPPLEMENT.jsonl').write_bytes(b''.join(p.canonical(r)for r in rows));print('supplement',len(rows),'match')
if __name__=='__main__':run()
