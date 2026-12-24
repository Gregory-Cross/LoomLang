import pathlib,re,hashlib,json,subprocess
q=pathlib.Path(__file__).resolve().parents[1];src=q/'stage/compiler/m2/runtime/a1_runtime.c';s=src.read_text();names=['a1_hand','a1_carry','a1_receive'];bodies={}
for name in names:
 start=re.search(r'^(?:bool|void) '+name+r'\(',s,re.M).start();end=s.index('\n}',start)+2;bodies[name]=s[start:end]
harness=(q/'delivery/helper-harness.c').read_text();split='/* EXACT_HELPERS */';assert harness.count(split)==1
out=harness.replace(split,'\n'.join(bodies.values()));p=q/'helper-test.c';p.write_text(out)
print(json.dumps({k:hashlib.sha256(v.encode()).hexdigest() for k,v in bodies.items()}),flush=True)
r=subprocess.run(['gcc','-std=c11','-O2','-Wall','-Wextra',str(p),'-o',str(q/'helper-test')],capture_output=True,text=True);print(r.stderr,end='');r.check_returncode();subprocess.run([str(q/'helper-test')],check=True,timeout=20)
