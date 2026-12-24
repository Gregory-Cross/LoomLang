"""Bound E3 evaluator quickstart, safe record summary only. Run each selected row under shared lock."""
import json,hashlib,pathlib,subprocess,sys,re
q=pathlib.Path(__file__).resolve().parent
name=sys.argv[1];p=q/'delivery/page/prove'/f'start-{name}.json';out=q/'e3-build'
expected={
'0':('Result: 0',28,2),'1':('Result: 1',158,9),'4':('Result: 16',638,50),'7':('Result: 49',1191,106),
'bad':('Result: option.0(⟨⟩)',6,0),'4-exact':('Result: 16',638,50),'4-W-short':('Stopped: work',None,None),'4-C-short':('Stopped: construction',None,None)}
r=subprocess.run(['python3','-B',str(q/'inputs/reference/ocaml/linux-quickstart.py'),str(out),'run',str(p)],capture_output=True,text=True,timeout=90)
assert r.returncode==0,(name,r.returncode,r.stdout[:120],r.stderr[:120])
lines=r.stdout.splitlines(); want,w,c=expected[name]
assert lines[0].startswith(want),name
m=re.fullmatch(r'Paid in all: (\d+) work and (\d+) construction\.',lines[1]);assert m
got=[int(m[1]),int(m[2])]
if w is not None:assert got==[w,c],name
f=out/'record.jsonl';h=hashlib.sha256();n=0;count=0
with f.open('rb') as stream:
 for line in stream:h.update(line);n+=len(line);count+=1
print(json.dumps({'start':name,'start_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'end':lines[0],'paid':got,'record_sha256':h.hexdigest(),'record_bytes':n,'record_lines':count,'status':'MATCH'},ensure_ascii=False))
