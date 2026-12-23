"""Run the delivered model.py over the delivered 2,909 documents and compare with the delivered answers of the second model.
Usage: python3 -I replay.py FOLDER-WITH-model.py RAW-FOLDER (made by the delivery's unpack.py)"""
import sys,json,importlib.util
sp=importlib.util.spec_from_file_location('t',sys.argv[1]+'/model.py');T=importlib.util.module_from_spec(sp);sp.loader.exec_module(T)
J=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'))
docs=[json.loads(l) for l in open(sys.argv[2]+'/ALL-DOCUMENTS.jsonl')];ans=[json.loads(l) for l in open(sys.argv[2]+'/INDEPENDENT-RESULTS.jsonl')]
print(len(docs),len(ans),'keys of an answer',list(ans[0]))
a=lambda x:x.get('answer',x.get('result') if 'events' not in x else x)
ends={};same=0;ev=0
for d,x in zip(docs,ans):
    d=d.get('document',d.get('doc',d)) if 'root' not in d else d
    r=T.run(d);x=a(x);same+=J(r)==J(x);ends[r['end']]=ends.get(r['end'],0)+1;ev+=len(r['events'])
print('same',same,'events',ev,'ends',ends)
