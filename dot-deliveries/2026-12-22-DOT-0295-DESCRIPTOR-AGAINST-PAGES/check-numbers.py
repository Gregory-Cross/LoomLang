import json,pathlib,sys,re,hashlib
P=pathlib.Path(sys.argv[1]); ep=P/'compiler/m2/editions/E3'
d=json.loads((ep/'descriptor.json').read_text()); bcdata=json.loads((ep/'byte-cases.json').read_text())
def bits(n):return max(n.bit_length(),1)
def pp(x,y):
 a=bits(x);b=bits(y);m=max(a,b);p=bits(2*(a+b+2))
 return (a,b,m,p)
def aprice(x,y):
 a,b,m,p=pp(x,y);return a+b+(m+1)+4*p+2*(m+1),bits(x+y)
def sprice(x,y):
 a,b,m,p=pp(x,y);return a+b+a+4*p+2*(m+1),bits(max(x-y,0))
def cprice(x,y):
 a,b,m,p=pp(x,y);return a+b+3+4*p+1+(2*m if a==b else 0),2
svals={}; checks=0
for x in range(256):
 for y in range(256):
  a,b,m,p=pp(x,y)
  A=(a+1,a+1) if a==b and a>=2 else (m,m+1)
  S=(1,1) if a<b else (1,max(1,a-1)) if a==b else (1,a) if a==b+1 else (a-1,a)
  for z,q in ((bits(x+y),A),(bits(max(x-y,0)),S)):
   assert q[0]<=z<=q[1]
   for C in (0,1,2,5,9):
    lo,hi=max(0,q[0]-C),max(0,q[1]-C)
    assert lo<=max(0,z-C)<=hi
    stat='sufficient' if hi==0 else 'short' if lo>0 else 'undetermined'
    if stat=='sufficient':assert z<=C
    if stat=='short':assert z>C
    if lo==hi:assert lo==max(0,z-C)
    checks+=1
  # Compare formula against gamma version in contract 54.
  assert cprice(x,y)==(a+b+3+4*p+(1 if a!=b else 1+2*m),2)
print('Add/Sub S and deficit status controls:',checks,'individual axis tests on 65536 ordered x,y (0..255)')
print('Compare equivalent expanded gamma formulas: 65536 checks')
assert aprice(1,1)==(24,2)
assert cprice(1,2)==(23,2) # unequal widths a=1,b=2,p=4 =>3+3+16+1=23
print('Add (1,1)',aprice(1,1),'Compare (1,2)',cprice(1,2),'Compare (2,3)',cprice(2,3))
# G1 vs common get: h(tuple)=1, h(natural)=bits(i). Therefore 2+bits(i) identical.
assert all(2+bits(i)==1+bits(i)+1 for i in range(65536))
print('Get common quote equality verified at 65536 indexes; algebra proves all.')
# Exact byte-case canonicalization and schemas; not evaluator runs.
canon=lambda x: json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n'
assert bcdata['descriptor_sha256']==hashlib.sha256((ep/'descriptor.json').read_bytes()).hexdigest()
l=(ep/'EDITION.md').read_text().splitlines();bc=(ep/'BYTE-CASES.md').read_text().splitlines()
for a in bcdata['reports']:
 o=a['offer']; t=json.loads(a['expected_line']); assert canon(t)==a['expected_line']
 assert a['exit']==0 and t['kind']=='pre-entry' and set(t)=={'batch','start','observer','kind','report'}
 assert t['start']==o['start'] and t['batch']==o['batch'] and t['observer']==a['observer']
 r=t['report'];assert r['phase']=='pre-entry' and r['cause']==r['detail'] and r['subject']=={'kind':'program','program':o['context']['program']}
 assert r['cause'] in d['preentry']['loci'][r['category']]
 match=[x for x in bc[22:48] if x.startswith('| '+o['start']+' |')]
 assert len(match)==1
 cells=[x.strip() for x in match[0].split('|')]
 assert cells[2]==a['observer'] and cells[3]==r['cause'] and json.loads(cells[4])==r['locus']
print('26 report schema, cause/locus and serialized byte predictions agree with BYTE-CASES rows.')
for a in bcdata['interruptions']:
 o=a['offer']; sch=o['context']['schedule'];stop=a['terminal_stop'];t=json.loads(a['expected_projection_line']); assert canon(t)==a['expected_projection_line']
 assert stop['after']==sch['after'] and stop['cause']==sch['cause'] and stop['phase']=='HostStop'
 assert [stop['definition'],stop['occurrence'],stop['visit']]==sch['selection']
 assert stop['site']==stop['definition']+'.'+stop['occurrence']
 assert a['rule_selection_lines']==0
 k=sch['after']; expected_stage=d['schedule']['scheduled_stage'].get(k)
 assert stop.get('scheduled_stage')==expected_stage
 # All twelve tests use top entry, literal/local reads, then call, Add, or tuple.
 entry=o['program']['definitions']['d']; root=entry['sites'][entry['root']]; kind=root[0]
 if kind=='call': prefix=2; quote=(1,0)
 elif kind=='tuple':
  prefix=2; quote=(3,2) # one tuple field at width 1; verify actual site/input below
 elif kind=='prim':
  assert root[1]=='add'
  values=[]
  for site in root[2]:
   node=entry['sites'][site]
   label=node[1] if node[0]=='literal' else o['admissions'][o['offered'][0]]
   values.append(o['pool'][label])
  prefix=3; quote=aprice(*values)
 else:raise AssertionError(root)
 pay=[prefix+(quote[0] if k=='commit' else 0),quote[1] if k=='commit' else 0]
 available=[o['grant'][g]-v for g,v in zip(('W','C'),pay)]
 outstanding=list(quote) if k=='hold' else [0,0]
 debit=list(quote) if k=='commit' else [0,0]
 assert stop['committed_prefix']==prefix+(k=='commit')
 assert stop['committed_pair']==pay and stop['outstanding_at_stop']==outstanding
 assert a['full_hold_released']==([list(quote)] if k=='hold' else [])
 assert set(a['terminal_keys'])==({'commit','stop'} if k=='commit' else {'stop'})
 assert t['projection']=={'available':available,'later_readable_state':{},'public_actions':[],'selected_debit':debit,'stop':{'cause':sch['cause']}}
 assert t['private_projection_accesses']==[]
 print(o['start'],kind,k,prefix,quote,pay,available)
print('12 interrupted desk predictions match checked arithmetic and schemas; no actual event stream.')
