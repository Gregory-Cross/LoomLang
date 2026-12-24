import sys,runpy,pathlib,re
tree=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2]); out.mkdir()
sys.path.insert(0,str(tree/'reference/ocaml'))
r=runpy.run_path(str(tree/'reference/ocaml/run.py'))
locks=r['lock_entries'](r['SOURCE_LOCK']+r['SWITCH_LOCKS']['regular'],18)
names=r['stage_sources'](out,False,locks)
for n in names:
    want=r['expected_binding'](n,r['REGULAR_SOURCES'][n]) if n in r['REGULAR_SOURCES'] else locks[pathlib.Path(n)]
    if r['binding'](out/n,n)!=want: print('mismatch',n)
L=runpy.run_path(str(tree/'reference/ocaml/tests/limits.py'))
for m,t,num,small in L['CUTS']: 
    b=(out/(m+'.ml')).read_bytes(); print(m,(t%num).strip(),b.count((t%num).encode()), 'word', len(re.findall(rb'(?<![\w])'+num.encode()+rb'(?![\w])',b)))
print('step4', (out/'driver.ml').read_bytes().count(b'if (((size) > (input_bound))) then'))
