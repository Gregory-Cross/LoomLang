# the documents with a short division keep what they show: their work grant loses the a+4 steps that the row no longer costs
import json,re,sys,os,hashlib
sys.dont_write_bytecode=True; sys.path.insert(0,'checks'); sys.argv=['x']
import compare as C, later as L
from concurrent.futures import ThreadPoolExecutor
ev=os.environ['S']+'/ev4/evaluator'
docs=L.lines('later.jsonl'); old=[json.loads(l) for l in L.lines('later-expected.jsonl')]
less={'divmod-0-y':5,'divmod-31-32':35,'divmod-short':7}
out=[];ch=[]
for l,o in zip(docs,old):
    base,_,k=o['name'].rpartition('-')
    if base in less and k!='Z':
        W=json.loads(l)['grant']['W']; new=re.sub(r'"W": ?%d\b'%W, lambda m:m[0].replace(str(W),str(W-less[base])), l); assert new!=l
        ch.append((o['name'],W,W-less[base])); l=new
    out.append(l)
with ThreadPoolExecutor(4) as p:
    ans=list(p.map(lambda l:C.ask(ev,l),out)); dig=list(p.map(lambda l:L.reads(ev,l),out))
for l0,l,o,a in zip(docs,out,old,ans):
    if L.kinds(l0,o)!=L.kinds(l,a): print('other kind',o['name'],L.kinds(l0,o)^L.kinds(l,a))
print(ch); print(sum(any(o[k]!=a[k] for k in C.OBSERVERS) for o,a in zip(old,ans)),'documents have another answer')
rows=[json.dumps({"name":o['name'],"sha256":hashlib.sha256(l.encode()).hexdigest(),**a},ensure_ascii=False,separators=(",",":")) for o,l,a in zip(old,out,ans)]
for n,t in (('later.jsonl',out),('later-expected.jsonl',rows),('later-digits.jsonl',[json.dumps(d,separators=(",",":")) for d in dig])):
    open('checks/'+n,'wb').write(("\n".join(t)+"\n").encode())
