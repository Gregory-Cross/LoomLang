"""keys.py IN OUT: puts the key that the evaluator expects before each document."""
import json,sys
o=open(sys.argv[2],'w')
for l in open(sys.argv[1]):
    a,j=l.rstrip('\n').split('\t'); d=json.loads(j); k=d.get('fixture_key') or f"{d.get('batch')}/{d.get('start')}"; r=d.get('reading')
    o.write(f"{a}\t{k}{'/'+r if isinstance(r,str) else ''}\t{j}\n")
