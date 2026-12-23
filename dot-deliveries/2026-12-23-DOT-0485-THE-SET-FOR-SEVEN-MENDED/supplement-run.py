"""Run digest-only supplemental set. No raw record retention."""
import pathlib,json,csv,subprocess,hashlib,sys,shlex
if len(sys.argv)!=2:raise SystemExit("Pass command template: './evaluator {key} {observer} program-stdin {bytes}'")
p=pathlib.Path(__file__).resolve().parent
expected={(r['name'],r['observer']):r for r in csv.DictReader((p/'supplement-expected.tsv').open(),delimiter='\t')}
bad=0
for raw in (p/'supplement-starts.jsonl').read_bytes().splitlines(keepends=True):
 d=json.loads(raw)
 for obs in ['ordinary','linked-exact']:
  r=expected[d['start'],obs]
  cmd=[a.format(key=d['batch']+'/'+d['start'],observer=obs,bytes=len(raw)) for a in shlex.split(sys.argv[1])]
  try:
   x=subprocess.run(cmd,input=raw,capture_output=True,timeout=20)
   match=x.returncode==int(r['exit']) and len(x.stdout)==int(r['bytes']) and hashlib.sha256(x.stdout).hexdigest()==r['sha256']
  except subprocess.TimeoutExpired: match=False
  print(d['start'],obs,'MATCH' if match else 'DIFFERENT_OR_INCOMPLETE')
  bad+=not match
raise SystemExit(bool(bad))
