'''Ten isolated mutations of exact helper bodies; run independent harness, not kept native tests.'''
import pathlib,re,subprocess,json,hashlib
q=pathlib.Path(__file__).resolve().parents[1];s=(q/'stage/compiler/m2/runtime/a1_runtime.c').read_text();full={}
for name in ('a1_hand','a1_carry','a1_receive'):
 p=re.search(r'^(?:bool|void) '+name+r'\(',s,re.M).start();full[name]=s[p:s.index('\n}',p)+2]
M=[('carry-omit-final','a1_carry','j<r->im->nodes[call].arity?given[j]','j+1<r->im->nodes[call].arity?given[j]'),('carry-nonempty-spare','a1_carry',':(cell){0}',':given[0]'),('carry-reverse','a1_carry','?given[j]','?given[r->im->nodes[call].arity-1-j]'),('hand-write-first','a1_hand','pass[j]=*from;','pass[0]=*from;'),('hand-holder-first','a1_hand','.holder=pass+j;','.holder=pass;'),('hand-no-clear','a1_hand','*from=(cell){0};','/* omit clear */'),('hand-no-assigned-check','a1_hand','!paid->assigned || ',' '),('receive-wrong-payer','a1_receive','t->payer=t->activation;','t->payer=f->number;'),('receive-wrong-origin','a1_receive','f->origin=r->waiting;','f->origin=f->origin;'),('receive-wrong-activation','a1_receive','t->activation=f->number;','t->activation=t->activation;')]
h=(q/'delivery/helper-harness.c').read_text();results=[]
for label,name,a,b in M:
 f=full.copy();assert f[name].count(a)==1,(label,a);f[name]=f[name].replace(a,b);p=q/'mutant.c';out=h.replace('/* EXACT_HELPERS */','\n'.join(f.values()));p.write_text(out);binary=q/'mutant';r=subprocess.run(['gcc','-std=c11','-O2',str(p),'-o',str(binary)],capture_output=True,timeout=20);assert r.returncode==0,label
 z=subprocess.run([str(binary)],capture_output=True,timeout=15);results.append({'fault':label,'exit':z.returncode,'detected':z.returncode!=0,'mutated_helper_sha256':hashlib.sha256(f[name].encode()).hexdigest()})
print(json.dumps(results,indent=2))
