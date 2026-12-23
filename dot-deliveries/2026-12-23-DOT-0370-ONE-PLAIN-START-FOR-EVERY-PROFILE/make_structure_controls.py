import pathlib,json,copy
P=pathlib.Path(__file__).parent
rows=[r for p in [*sorted(P.glob('STARTS-*.json')),*sorted(P.glob('SUPPLEMENT-*.json'))] for r in json.loads(p.read_text())]
out=[]
for r in rows:
 d=r['start'];rid=r['id'];p=r['profile']
 if r['expect'] not in ('return','boundary','refusal'):continue
 if 'reading' in d and 'statement' not in d:continue
 s=d['program']['definitions']['d']['sites']
 if s.get('r',[None])[0] not in ('let','case_of','for'):continue
 x=copy.deepcopy(r);d=x['start'];x['id']=d['start']=rid+'-select-priced'
 d['selection']=['d','x',1]
 if 'fixture_key' in d:d['fixture_key']='PANEL/'+d['start']+'@synthetic'
 x['why']='INFERENCE prior structural selection was invalid for linked-exact; select a paid operand x; frozen original classification preserved.'
 out.append(x)
# Price/record distinctions: same ordinary entry then local vs held stop using known correct templates.
for p in ('b8-pair','b13-pair','a1-add-pair','a3a-pair','a3b-pair'):
 r=next(r for r in rows if r['id']==p+'-local'+('-statement' if p in ('b13-pair','a1-add-pair') else ''))
 for stage in ('before-quote','hold','commit'):
  x=copy.deepcopy(r);d=x['start'];x['id']=d['start']=p+'-schedule-'+stage
  d['selection']=['d','r',1];d['context']['schedule']={'selection':['d','r',1],'after':stage,'cause':'panel'}
  if 'fixture_key' in d:d['fixture_key']='PANEL/'+d['start']+'@synthetic'
  x['expect']='stop' if (p.startswith('a3') or p=='b8-pair' and stage in ('hold','commit') or p in ('b13-pair','a1-add-pair') and stage=='before-quote') else 'tool'
  x['value']=None;x['debit']=None;x['why']='SOURCE PI E3,B8,B13 schedule stage distinction'
  out.append(x)
for i in range(0,len(out),40):
 (P/f'STRUCTURE-{i//40:02}.json').write_text(json.dumps(out[i:i+40],ensure_ascii=False,indent=1)+'\n')
print(len(out))
