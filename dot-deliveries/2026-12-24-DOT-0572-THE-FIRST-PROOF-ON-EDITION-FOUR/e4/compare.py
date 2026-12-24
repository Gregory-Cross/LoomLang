"""Compare byte-exact resolved constructor output to independent JSON reader.
Run from card root with the supplied capped lean.sh. Output manifests only."""
import pathlib,subprocess,sys,hashlib,json,re,time
p=pathlib.Path(sys.argv[1]);gen=pathlib.Path(__file__).parent;wrapper=pathlib.Path(sys.argv[2])
out=[]
def sha(raw):return hashlib.sha256(raw).hexdigest()
for n in ('08','10','12'):
  ref=p/f'programs/{n}.json';lean=gen/f'Generated/P{n}.lean'
  expected=subprocess.check_output([sys.executable,'-B',str(gen/'read_json.py'),str(ref)])
  start=time.monotonic();r=subprocess.run(['bash',str(wrapper),'--run',str(lean)],capture_output=True,timeout=330)
  b=r.stdout;ax=[]
  while b.startswith(b"'Generated."):
    a,_,b=b.partition(b'\n');ax.append(a.decode())
  good=all(set(re.findall(r'\[(.*?)\]',a)[0].split(', '))<={'propext','Classical.choice','Quot.sound'} for a in ax)
  N=len(json.loads(ref.read_bytes())['program']['definitions'])
  row=dict(program=n,source_sha256=sha(ref.read_bytes()),generated_sha256=sha(lean.read_bytes()),generated_bytes=lean.stat().st_size,expected_bytes=len(expected),actual_bytes=len(b),expected_sha256=sha(expected),actual_sha256=sha(b),equations=len(ax),expected_equations=N,allowed_axioms=good,exit=r.returncode,elapsed=round(time.monotonic()-start,3),status='PASS' if b==expected and len(ax)==N and good and r.returncode==0 else 'RETURN',stderr=r.stderr.decode()[-1500:])
  print(json.dumps(row),flush=True);out.append(row)
