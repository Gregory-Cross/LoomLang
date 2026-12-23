import json,pathlib,re,sys,collections,hashlib,gzip,base64
src=pathlib.Path(sys.argv[1]);old=pathlib.Path(sys.argv[2]);hist={}
for m in json.loads((old/'ARCHIVES.json').read_text()):
 b=base64.b64decode(''.join((old/x).read_text() for x in m['chunks']));assert hashlib.sha256(b).hexdigest()==m['gzip_sha256']
 raw=gzip.decompress(b);assert hashlib.sha256(raw).hexdigest()==m['sha256'] and len(raw)==m['bytes']
 for z in map(json.loads,raw.splitlines()):
  if 'input_sha256'in z:hist[z['id'],z['observer'],z['input_sha256']]=z
stats=collections.Counter();gaps=collections.Counter();order=[];rows=[]
def omitted(e):
 s=(e.get('reason','')+' '+str(e.get('report',''))).lower()
 # Candidate missing family, not a proof of exact semantic cause.
 tests=[
 ("G02/G03 external key or byte count",r'argv\[|fixture.key|fixture key|byte count|purchase key|key differs'),
 ("F13 full multiple-ground count",r'pre-entry faults|multiple.*ground|several.*ground|no report is defined'),
 ("G30/G31 binder scope",r'binder|not in scope|unresolved local|unbound local|local name'),
 ("S07/S08/S09/S11/G07-G12 route/mode/key/reading/schedule",r'needs admission.mode|belongs to|not both|fragment|schedule|interven|mode|statement|code for both|before.quote|after.commit|metered|reading'),
 ("G38/G39 live operand/semantic/resource bounds",r'walk|limit|unmatched|analysis as.*operand|uncovered contribution|unsupported.*operand'),
 ("F08-F12 choice/rule grounds, G21/G36/G37",r'choice|constructor|pattern|rule|branch|head|declaration|case number|case count'),
 ("F07/profile row",r'missing.operation|profile|operation row'),
 ("G13-G20 catalogue/admission/reference",r'pool|catalogue|admission|offered|handle|reserved|duplicate|cycle'),
 ("G22-G34 graph/name/call",r'child|site|definition|parameter|arity|call|literal|connected|tree|name|entry'),
 ("F01/F04-F06 grant/selection",r'grant|selection|visit'),
 ("S-shape/profile discriminator",r'missing member|expected|unknown member|field outside|form|object|array|natural|numeral|string'),
 ("T lexical transport",r'byte|utf|escape|container|start document|unexpected')
 ]
 for group,pattern in tests:
  if re.search(pattern,s):return group
 return "unclassified evaluator omission / behavior"
for f in sorted(src.glob('*.jsonl')):
 for x in map(json.loads,f.open()):
  panel=x['panel'];t=x['table'];e=x['evaluator'];w=x['prepare'];stats[panel,'total']+=1
  if e['status']=='RUN':want='PASS'
  elif e['status'] in ('TOOL','PRE'):want=e['status']
  else:want=None
  same=want is not None and t['status']==want
  stats[panel,'agree' if same else 'incomplete' if want is None else 'different']+=1
  stats[panel,'pair',t['status'],e['status']]+=1
  if not same:
   why='evaluator or harness incomplete' if want is None else 'table overbroad '+t['rule'] if t['status']=='TOOL' else 'omitted '+omitted(e) if t['status']=='PASS' else 'ground model / precedence '+t['rule']+' vs '+omitted(e)
   gaps[panel,why]+=1;rows.append(dict(id=x['id'],panel=panel,observer=x['observer'],sha=x['sha256'],table=t,evaluator=e,classification=why))
  if same and t['status']=='TOOL':
   m=re.search(r' at (/(?:[^\n]*)|<document>)$',e.get('reason','').strip())
   if m:
    pointer='' if m[1]=='<document>' else m[1]
    stats[panel,'same verdict explicit pointer equal' if pointer==t['path'] else 'same verdict explicit pointer differs']+=1
   else:stats[panel,'same verdict no comparable pointer']+=1
  prior=hist.get((x['id'],x['observer'],x['sha256']))
  if prior:
   stats[panel,'historic matched']+=1
   expected=prior['status'].split(':')[0];expected='RUN' if expected=='BOUNDARY' else expected
   stats[panel,'historic current status agree' if expected==e['status'] else 'historic current status differs']+=1
  if panel=='order':order.append(x)
print("COUNTS")
for k,n in sorted(stats.items()):print(n,*k,sep='\t')
print("GAPS")
for k,n in gaps.most_common():print(n,*k,sep='\t')
print("ORDER")
for x in order:print(json.dumps(x,ensure_ascii=False,separators=(',',':')))
print("ALL DISAGREEMENT ROWS")
for x in rows:print(json.dumps(x,ensure_ascii=False,separators=(',',':')))
