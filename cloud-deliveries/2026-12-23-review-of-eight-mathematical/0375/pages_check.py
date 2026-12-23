"""Usage: python3 pages_check.py CLONE BUILD_FOLDER   (the clone has the newcomer pages, the corrected pages and starts/)
Runs the page's own two commands on every start; the let example of exercise 7; <6,2,0> in exercise 8; counts call and get lines."""
import json,pathlib,re,subprocess,sys,collections
R,Bd=map(lambda x:pathlib.Path(x).resolve(),sys.argv[1:3]); S=R/'docs/start'; k=collections.Counter()
def run(p):
    a=subprocess.run([sys.executable,str(R/'reference/ocaml/linux-quickstart.py'),str(Bd),'run',str(p)],capture_output=True,text=True)
    if a.returncode: return 'refused '+a.stderr,''
    b=subprocess.run([sys.executable,str(S/'read_record.py'),str(Bd/'record.jsonl')],capture_output=True,text=True)
    assert b.returncode==0 and 'The sums agree.' in b.stdout; return a.stdout,b.stdout
for f in sorted((S/'starts').glob('*.json')):
    a,b=run(f); k[a.split(':')[0]]+=1; c=re.findall(r'^ *\d+  (\w+)',b,re.M).count
    print(f.stem,' | '.join(a.splitlines()[:2]),'| call',c('call'),'get',c('get'))
print(dict(k))
ex=json.loads(re.search(r'```json\n(.*?)```',(S/'EXERCISES.md').read_text(),re.S)[1].join('{}'))
d=json.loads((S/'first.json').read_text()); d['pool']['one']=1; d['grant']={'W':1000,'C':100}; d['program']['definitions']['main']={'parameters':['x'],**ex}
t=Bd/'try.json'; t.write_text(json.dumps(d)); print('let example, x = 5:',run(t)[0].splitlines()[:2])
d=json.loads((S/'starts/e08-6-2.json').read_text()); d['pool'][d['admissions']['input']]=['tuple',['six','two','zero']]; t.write_text(json.dumps(d)); print('ex 8 with <6,2,0>:',run(t)[0].splitlines()[0])
