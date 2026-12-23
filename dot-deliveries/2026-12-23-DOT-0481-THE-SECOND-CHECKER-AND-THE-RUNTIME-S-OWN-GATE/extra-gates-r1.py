# Separate safe gate candidate: two variables with cells swapped in an otherwise all-variable rule.
from pathlib import Path
exec((Path(__file__).resolve().parent/'test.py').read_text().split('docs=[]')[0])
d=read('rules');d['program']['definitions']['d']['sites']['r']=['call','f',['a','extra']]
d['program']['definitions']['f']['parameters']=['n','m']
d['program']['definitions']['d']['sites']['extra']=['literal','one']
for h in d['program']['definitions']['f']['rules']:h['patterns'].append(['var','y'])
try:
 c=emit(d).decode()
 m=re.search(r'(static const pattern heads_\d+\[\]=\{)(.*)(\};)',c);assert m
 x=m[2]; rows=re.findall(r'\{([^{}]+)\}',x);assert len(rows)==5
 a,b=rows[:2];a=a.split(',');b=b.split(',');a[2],b[2]=b[2],a[2];rows[:2]=[','.join(a),','.join(b)]
 mut=c[:m.start(2)]+','.join('{'+r+'}' for r in rows)+c[m.end(2):]
 log('RULE-ORDER',dict(source=sha(mut.encode()),good=both(d,c.encode()),old=both(d,mut.encode())[0],new=both(d,mut.encode())[1]))
except Exception as e:log('RULE-ORDER',dict(emitter=str(e)[:180]))
