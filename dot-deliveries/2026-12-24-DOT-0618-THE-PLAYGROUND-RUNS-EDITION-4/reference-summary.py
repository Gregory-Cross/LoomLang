"""Private expected common-view summary: read sealed E4 compressed record, no raw public output."""
from pathlib import Path
import json,lzma,csv,hashlib,sys
if hasattr(sys,"set_int_max_str_digits"):sys.set_int_max_str_digits(0)
base=Path(sys.argv[1]);out=Path(sys.argv[2]);H=lambda b:hashlib.sha256(b).hexdigest()
want={(r['name'],r['observer']):(int(r['exit']),int(r['bytes']),r['sha256']) for r in csv.DictReader((base/'expected.tsv').open(),delimiter='\t')}
def names(p):
 if not p or 'reference' not in p:return None
 formed='header'in p or 'natural'in p or ('route'in p and p['route']=='tuple')
 return {'value':p['reference'],'formed':p.get('slots',[]) if formed else None}
with lzma.open(base/'records.jsonl.xz','rt',encoding='utf-8') as f,out.open('w') as g:
 for line in f:
  n,o,t=json.loads(line);exit,sz,sha=want[n,o];assert (len(t.encode()),H(t.encode()))==(sz,sha)
  if exit==2:r={'kind':'refusal'}
  else:
   seq=[json.loads(l) for l in t.splitlines()]
   last=seq[-1]
   if last['kind']=='pre-entry':r={'kind':'report','report':last['report']}
   else:
    events=[]
    for e in seq:
     if e['kind']=='private-event':
      fr={x['phase']:x for x in e['fragments']};q=fr.get('Quote');src=e.get('source',{});operands=([src['reference']] if e['event']=='entry' else [x['reference'] for x in src.get('operands',q.get('prepayment',[]) if q else [])]) if q else None
      events.append({'site':e['site'],'visit':e['visit'],'activation':e['activation'],'requested':e['requested'],'paid':e['event_debit'],'left':e['settled'],'operandNames':operands,'stage':names(fr.get('Stage')),'commit':names(fr.get('Commit',{}).get('publication')),'free':[]})
     elif e['kind']=='private-structure' and events:
      tr=e.get('transition')
      if tr=='let-extension':events[-1]['free'].append('let '+e['site'])
      if tr=='analysis-select':
       sel=e['selection'];k=sel['kind'];desc={'branch':'branch '+str(sel.get('position')),'else':'otherwise','Q-CaseNone':'nothing'}.get(k)
       if desc:events[-1]['free'].append(e['site']+' takes '+desc)
      if tr=='rule-selection' and e['selection']=='matched':events[-1]['free'].append('rule '+str(e['selected']['rule'])+' of '+e['selected']['body']['definition'])
    outcome={k:v for k,v in last['projection'].items() if k not in ('public_actions','later_readable_state')}
    r={'kind':'run','paid':next(e['committed_pair'] for e in reversed(seq) if e['kind']=='private-event'),'outcome':outcome,'events':events}
  g.write(json.dumps({'name':n,'observer':o,'ref_sha':sha,'ref_bytes':sz,**r},ensure_ascii=False,separators=(',',':'))+'\n')
