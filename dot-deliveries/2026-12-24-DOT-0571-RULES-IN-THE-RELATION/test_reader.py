import sys,pathlib,json,collections
q=pathlib.Path('q0571');sys.path.insert(0,str(q/'delivery'));import rule_reader;sys.path.insert(0,str(q/'inputs/compiler/m2/machine'));import a1_emit
c=collections.Counter()
for p in sorted((q/'inputs/compiler/m2/editions/E3/tests/documents').glob('*.json')):
 try:b=p.read_bytes();d=json.loads(b);defs=d['program']['definitions'];assert any('rules'in v for v in defs.values());x=a1_emit.emit(b,'production')[0];assert b'a1_match(' in x
 except:continue
 try:m=rule_reader.read(x,d);c['pass']+=1;print(p.name,'PASS')
 except Exception as e:c[type(e).__name__,str(e)[:140]]+=1;print(p.name,str(e)[:140])
print(c)
