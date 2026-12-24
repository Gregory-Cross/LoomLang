"""Focused source/record predicates for the pre-frozen thirty. No name-only credit."""
import pathlib,json,csv,re,lzma,sys,collections
r=pathlib.Path(sys.argv[1]);w=r/'work';t=w/'compiler/m2/editions/E4/tests'
def panel(old):
 f=t/'starts.jsonl' if old else w/'final-added-starts.jsonl';st=t/'SET.tsv' if old else w/'added-set.tsv'
 docs=list(csv.DictReader(st.open(),delimiter='\t'));bs=f.read_bytes().split(b'\n')[:-1]
 raw=lzma.open(t/'records.jsonl.xz','rt') if old else (w/'final-records.jsonl').open()
 rec=collections.defaultdict(list)
 for name,o,text in map(json.loads,raw):
  if o=='ordinary':rec[name]=list(map(json.loads,text.splitlines()))
 for row,b in zip(docs,bs):yield row['name'],b,rec[row['name']]
def tests(b,r):
 dup=False
 def pairs(z):
  nonlocal dup
  if len({k for k,v in z})!=len(z):dup=True
  return dict(z)
 try:d=json.loads(b,object_pairs_hook=pairs)
 except Exception:d={}
 if not isinstance(d,dict):d={}
 c=d.get('context',{});c=c if isinstance(c,dict) else {};schedule=c.get('schedule',{});schedule=schedule if isinstance(schedule,dict) else {}
 p=d.get('program',{});p=p if isinstance(p,dict) else {};defs=p.get('definitions',{});defs=defs if isinstance(defs,dict) else {}
 nodes=[(name,o,x) for name,v in defs.items() if isinstance(v,dict) and isinstance(v.get('sites'),dict) for o,x in v['sites'].items() if isinstance(x,list) and x]
 ev=[x for x in r if x.get('kind')=='private-event'];st=[x for x in r if x.get('kind')=='private-structure'];report=r[-1].get('report',{}) if r else {};terminal=r[-1].get('projection',{}) if r else {}
 def phase(event,after):return any(x['event']==event and x['terminal'].get('stop',{}).get('after')==after for x in ev)
 def prices(x):return next((z.get('e4_price',{}) for z in x['fragments'] if z['phase']=='Quote'),{})
 def stop(x,axis=None):return 'stop'in x['terminal'] and (axis is None or x['terminal']['stop'].get('axis')==axis)
 def form(x):return x.get('transition')
 grants=d.get('grant',{});grants=grants if isinstance(grants,dict) else {}
 # Direct lexical syntax with observed empty record; do not infer exact refusal reason for combined malformed cases.
 out={'bom':b.startswith(b'\xef\xbb\xbf') and not r,'duplicate':dup and not r,'leading-zero':bool(re.search(rb'[:\[,]\s*0[0-9]',b)) and not r,'negative-zero':bool(re.search(rb'[:\[,]\s*-0(?:[,}\]\s]|$)',b)) and not r,'boolean':bool(re.search(rb'[:\[,]\s*(true|false)(?:[,}\]\s]|$)',b)) and not r,'escape':b'\\'in b and not r,'white-space':b'\r'in b and bool(r),'extra-member':set(schedule)-{'selection','after','cause'}!=set() and not r,
 'missing-W':'W'not in grants and 'C'in grants and report.get('cause')=='missing-required-grant',
 'two-grounds':'W'not in grants and 'C'not in grants and isinstance(d.get('selection'),list) and d['selection'][-1:]==[0] and not r}
 out['dead-nullary']=any(name!=p.get('entry') and x[0]=='call' and len(x)==3 and x[2]==[] for name,o,x in nodes) and not r
 out['zero-head']=any(isinstance(v,dict) and v.get('parameters')==[] and any(isinstance(q,dict) and q.get('patterns')==[] for q in v.get('rules',[]) if isinstance(v.get('rules'),list)) for v in defs.values()) and bool(ev)
 out['lexical-scope']=any(form(x)=='let-extension' for x in st) and any(x['event']=='local' and 'let_site'in x.get('source',{}) for x in ev)
 out['let-missing']=any(x[0]=='let' and len(x)==3 and isinstance(defs[name].get('sites',{}).get(x[1]),list) and defs[name]['sites'][x[1]]==['local',name+'.'+o] for name,o,x in nodes) and not r
 out['add-shared']=any(x[0]=='prim' and len(x)==3 and x[1]=='add' and isinstance(x[2],list) and len(x[2])==2 and x[2][0]==x[2][1] for _,_,x in nodes) and any(x['event']=='add' for x in ev) and any(x.get('visit')==2 for x in ev)
 for a in ('before-quote','hold','commit'):out['compare-'+a]=phase('compare',a)
 out['add-hold']=phase('add','hold') and any(x.get('primitive',{}).get('route')=='natural-add' and x['terminal'].get('stop',{}).get('after')=='hold' for x in ev)
 out['sub-work']=any(x['event']=='sub' and stop(x,'work') and any('width_evidence'in f for f in x['fragments']) for x in ev)
 out['zero-shl']=any(prices(x).get('route')=='shl.zero' and prices(x).get('b',0)>=1001 and 'commit'in x['terminal'] for x in ev)
 out['positive-shl-cert']=any(prices(x).get('route')=='shl.natural' and prices(x).get('b',0)>=1001 and any('work_certificate'in f for f in x['fragments']) for x in ev)
 out['zero-shl-both-short']=any(prices(x).get('route')=='shl.zero' and stop(x,'work') and x['deficits']==[1,1] for x in ev)
 out['div-zero']=any(prices(x).get('route')=='divmod.zero' and 'commit'in x['terminal'] for x in ev)
 out['div-funded']=any(prices(x).get('route')=='divmod.funded' and x['terminal'].get('stop',{}).get('after')=='commit' for x in ev)
 out['analysis-open-cut']=any(form(x)=='analysis-subject-cut' and x.get('stop',{}).get('after')=='commit' for x in st)
 out['analysis-arm-cut']=any(form(x)=='analysis-select' and x.get('selection',{}).get('kind')=='branch' for x in st) and any(x['terminal'].get('stop',{}).get('after')=='before-quote' for x in ev) and not any(form(x)=='analysis-subject-cut' for x in st)
 out['ruled-work-cut']=any(form(x)=='rule-selection' and x.get('selection')=='unreached' for x in st)
 out['rule-unmatched']=any(form(x)=='rule-selection' and x.get('selection')=='unmatched' for x in st) and 'failure'in terminal
 out['B14-live']=any(x[0]=='prim' and len(x)==3 and isinstance(x[2],list) and any(isinstance(defs[name].get('sites',{}).get(k),list) and defs[name]['sites'][k][0]=='let' and len(defs[name]['sites'][k])==3 and isinstance(defs[name]['sites'].get(defs[name]['sites'][k][2]),list) and defs[name]['sites'][defs[name]['sites'][k][2]][0]=='case_of' for k in x[2] if isinstance(k,str)) for name,_,x in nodes) and not r
 nearby={'zero-shl':any(prices(x).get('route')=='shl.zero' and 'commit'in x['terminal'] for x in ev),'positive-shl-cert':any(prices(x).get('route')=='shl.natural' and any('work_certificate'in f for f in x['fragments']) for x in ev),'negative-zero':bool(re.search(rb'[:\[,]\s*-[0-9]',b)) and not r,'two-grounds':not r and not grants,'dead-nullary':any(x[0]=='call' and len(x)==3 and x[2]==[] for _,_,x in nodes) and not r,'zero-shl-both-short':any(prices(x).get('route')=='shl.zero' and stop(x,'work') for x in ev)}
 return out,nearby
pans={}
for old in (True,False):
 found=collections.defaultdict(list);near=collections.defaultdict(list)
 for n,b,rec in panel(old):
  a,z=tests(b,rec)
  for k,v in a.items():
   if v:found[k].append(n)
  for k,v in z.items():
   if v:near[k].append(n)
 pans['old' if old else 'new']=(found,near)
rows=[]
for x in json.loads((r/'delivery/THIRTY.json').read_text()):
 n=x['name'];f={k:dict(count=len(v[0][n]),examples=v[0][n][:4],nearby_count=len(v[1][n]),nearby_examples=v[1][n][:2]) for k,v in pans.items()}
 rows.append(dict(name=n,focus=x['focus'],**f,status='covered' if any(v['count'] for v in f.values())else 'not found by frozen predicates'))
print(json.dumps(rows,indent=2))
