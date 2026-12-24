import pathlib,subprocess,sys,hashlib,time,re,json
root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);lean=sys.argv[3];gen=pathlib.Path(__file__).parent;out.mkdir(exist_ok=True)
def sha(x):return hashlib.sha256(x).hexdigest()
rows=[]
for p in sorted(root.glob('*/program.json')):
 n=p.parent.name[:2];q=out/f'P{n}.lean';t=time.monotonic()
 r=subprocess.run([sys.executable,'-B',gen/'generate.py',p,q],capture_output=True,timeout=20)
 if r.returncode:
  rows.append(dict(n=n,status='generator refused',detail=r.stderr.decode()[-500:]));print(rows[-1],flush=True);continue
 ref=subprocess.check_output([sys.executable,'-B',gen/'read_json.py',p],timeout=20)
 harness=subprocess.check_output([sys.executable,'-B',gen/'check_equations.py',p],timeout=20)
 checked=q.with_suffix('.checked.lean');checked.write_bytes(q.read_bytes()+harness)
 # run executes actual Lean printer after kernel checks and axiom diagnostics
 try:r=subprocess.run([lean,'-j1','-s8192','--run',checked],capture_output=True,timeout=120)
 except subprocess.TimeoutExpired:rows.append(dict(n=n,status='timeout'));print(rows[-1],flush=True);continue
 b=r.stdout;axioms=[];k=0
 while b.startswith(b"'Generated."):
  line,sep,b=b.partition(b'\n');axioms.append(line.decode());k+=1
 expected=len(json.loads(p.read_text())['program']['definitions'])
 good=all(set(re.findall(r'\[(.*?)\]',a)[0].split(', ')) <= {'propext','Classical.choice','Quot.sound'} for a in axioms)
 status='PASS' if r.returncode==0 and b==ref and k==expected and good else 'DIFFERENCE'
 row=dict(n=n,status=status,source=sha(p.read_bytes()),lean=sha(q.read_bytes()),size=q.stat().st_size,harness_sha=sha(harness),defs=expected,axiom_lines=k,reference_bytes=len(ref),read_sha=sha(ref),print_sha=sha(b),time=round(time.monotonic()-t,3),exit=r.returncode,stderr=r.stderr.decode()[-500:])
 if status!='PASS':row['detail']=b[:300].decode(errors='replace')
 rows.append(row);print(row,flush=True);(out/'TABLE.json').write_text(json.dumps(rows,indent=2)+'\n')
