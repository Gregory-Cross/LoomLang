import json,hashlib,glob,pathlib,subprocess,blind,sys
P=pathlib.Path(__file__).resolve().parent;R=P.parent
def sha(b):return hashlib.sha256(b).hexdigest()
check=json.load(open(R/'inputs/compiler/m2/editions/E3/checks.json'))
candidates=[]
for d in json.load(open(R/'inputs/reference/ocaml/a3b-program-starts.json')):
 for sort in (False,True):
  candidates.append((d,(json.dumps(d,sort_keys=sort,separators=(',',':'),ensure_ascii=False)+'\n').encode()))
for f in glob.glob(str(R/'inputs/dot-deliveries/*/evaluator/smallest-display/*.json')):
 raw=pathlib.Path(f).read_bytes()
 candidates.append((json.loads(raw),raw))
rows=[]
for name,e in check['examples'].items():
 match=next(((d,b) for d,b in candidates if len(b)==e['bytes'] and sha(b)==e['sha256']),None)
 if not match:continue
 d,b=match
 for o in ('ordinary','linked-exact'):
  rc,expected=blind.evaluate(b,o)
  rows.append(dict(name=name,observer=o,document=b.decode(),expected_rc=rc,expected_sha256=sha(expected)))
if sys.argv[1]=='freeze':
 json.dump(rows,open(P/'CHECK-EXAMPLE-EXPECTED.json','w'),ensure_ascii=False,indent=2)
else:
 assert rows==json.load(open(P/'CHECK-EXAMPLE-EXPECTED.json'))
 for row in rows:
  d=json.loads(row['document']);b=row['document'].encode()
  r=subprocess.run([str(R/'build/evaluator'),d['batch']+'/'+d['start'],row['observer'],'program-stdin',str(len(b))],input=b,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=5)
  row.update(actual_rc=r.returncode,actual_sha256=sha(r.stdout),match=(r.returncode,sha(r.stdout))==(row['expected_rc'],row['expected_sha256']))
 json.dump(rows,open(P/'CHECK-EXAMPLE-ACTUAL.json','w'),ensure_ascii=False,indent=2)
 print([(r['name'],r['observer'],r['match']) for r in rows])
