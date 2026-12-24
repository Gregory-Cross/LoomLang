"""Form only legitimate archived/drawn documents: no new invalid-document probes."""
import pathlib,sys,re,csv,json,hashlib,random,collections
q=pathlib.Path(sys.argv[1]);w=pathlib.Path(sys.argv[2]);out=w/'panel'; out.mkdir(exist_ok=True)
def rows(p):return p.read_bytes().split(b'\n')[:-1]
def hash(b):return hashlib.sha256(b).hexdigest()
def stream(name,entries):
 data=b''.join(b+b'\n' for b in entries);(out/(name+'.jsonl')).write_bytes(data)
 return {'count':len(entries),'bytes':len(data),'sha256':hash(data)}
# The original expected answer says ordinary run: no document/refusal probing.
e3=q/'inputs/reference/lean/E3/checks'; a=rows(e3/'starts.jsonl');b=[json.loads(x) for x in rows(e3/'expected.jsonl')]
assert len(a)==len(b)==132
e3pos=[d for d,e in zip(a,b) if 'run' in e['ordinary']]
ed4=w/'src/reference/lean/E4/checks';a=rows(ed4/'later.jsonl');b=[json.loads(x) for x in rows(ed4/'later-expected.jsonl')]
assert len(a)==len(b)==305
later=[d for d,e in zip(a,b) if 'run' in e['ordinary']]
# E4 frozen set: verify bytes under actual SHA256SUMS, select both exit0 and
# normal computation sections only (not document/pre-entry validation).
s=rows(out/'starts.jsonl'); meta=list(csv.DictReader((out/'SET.tsv').read_text().split('\n'),delimiter='\t'))
exits=collections.defaultdict(list)
for x in csv.DictReader((out/'expected.tsv').read_text().split('\n'),delimiter='\t'):exits[x['name']].append(x['exit'])
assert len(s)==len(meta)==843
# Bind the metadata's row/document identity before selecting.
selected=[]
for d,m in zip(s,meta):
 assert json.loads(d)['start']==m['name'] or m['name'] in json.loads(d)['start']
 if exits[m['name']]==['0','0'] and 'pre-entry' not in m['section'].lower() and not m['section'].startswith('E4-a') and 'pre-entry' not in m['fact'].lower() and 'ground' not in m['fact'].lower():
  selected.append(d)
# 500 fresh legal draws, 25 per prior verified legitimate template. Natural
# substitutions avoid equal-content pool labels. No faults or malformed texts.
rng=random.Random(652)
prior=next((q/'inputs/dot-deliveries').glob('*0648*'))
import_manifest={r['path']:r for r in json.loads((prior/'OUTPUT_BINDINGS.json').read_text())['files']}
draw=[]
for p in sorted((prior/'documents').glob('*.json')):
 raw=p.read_bytes(); row=import_manifest['documents/'+p.name]; assert hash(raw)==row['sha256'] and len(raw)==row['bytes']
 for n in range(25):
  d=json.loads(raw); d['batch']='reader652'; d['start']=f'{p.stem}-{n:02}'
  vals=rng.sample(range(1,128),3)
  for k,v in zip(['one','two','input'],vals):d['pool'][k]=v
  draw.append(json.dumps(d,separators=(',',':'),ensure_ascii=False).encode())
assert len(draw)==500
summary={'E3':stream('E3-normal',e3pos),'E4-later':stream('E4-later-normal',later),'E4-frozen':stream('E4-frozen-normal',selected),'draw':stream('draw-normal',draw),'selection':'ordinary runs / both exit0 normal computation only; intentionally no malformed or pre-entry probe', 'seed':652}
(q/'author/PANEL-FREEZE.json').write_text(json.dumps(summary,indent=2)+'\n')
allrows=e3pos+later+selected+draw
summary['combined']=stream('combined-normal',allrows)
(q/'author/PANEL-FREEZE.json').write_text(json.dumps(summary,indent=2)+'\n')
