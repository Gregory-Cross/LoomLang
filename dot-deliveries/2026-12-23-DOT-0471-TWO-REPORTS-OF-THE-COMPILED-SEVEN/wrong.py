# New process per changed compiler because Python imports writer once.
import pathlib,subprocess,hashlib,sys,difflib
Q=pathlib.Path(__file__).resolve().parent.parent;D=Q/'delivery';S=Q/'source'
def run(script,out):
 a=subprocess.run([sys.executable,'-B',str(D/script)],stdout=(D/out).open('w'),stderr=(D/(out+'.err')).open('w'),timeout=180);return a.returncode
changes=[('A','compiler/m2/machine/calls.py','"written", str(len(roots)), str(len(grounds)), a2_subject.edition_name(profile)[1:], *columns','"written", str(len(roots)), str(len(grounds)), "4", *columns','wrong-A.py','WRONG-A.jsonl'),('B','compiler/m2/runtime/a1_runtime.c','limit,s->site,(unsigned long long)*v);','limit,s->site,(unsigned long long)1);','wrong-B.py','WRONG-B.jsonl')]
for n,p,old,new,script,out in changes:
 f=S/p;a=f.read_text();assert a.count(old)==1;b=a.replace(old,new,1);(D/('wrong-'+n+'.patch')).write_text(''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile='a/'+p,tofile='b/'+p)));f.write_text(b)
 try:print(n,run(script,out),flush=True)
 finally:f.write_text(a);assert hashlib.sha256(f.read_bytes()).hexdigest()==hashlib.sha256(a.encode()).hexdigest()
p=D/'repair-b.patch';subprocess.run(['git','apply','-R',str(p)],cwd=S,check=True)
try:print('oldB',run('old-B.py','OLD-B.jsonl'),flush=True)
finally:subprocess.run(['git','apply',str(p)],cwd=S,check=True)
