import json,subprocess,glob,sys,hashlib,concurrent.futures as cf
S=sys.argv[1]; D=glob.glob(S+'/w/0307/dot-deliveries/*0307*')[0]+'/'
idx=json.load(open(D+'EXPECTED-INDEX.json')); ok=bad=0
def sl(r): return open(D+r['file'],'rb').read()[r['offset']:r['offset']+r['bytes']]
def one(e):
    doc=sl(e['start_bytes']).rstrip(b'\n'); d=json.loads(doc)
    p=lambda ev:subprocess.run([ev,d['batch']+'/'+d['start'],e['observer'],'program-stdin',str(len(doc))],input=doc,capture_output=True)
    return e['start'],p(S+'/ref55/evaluator').stdout==sl(e['old']),p(S+'/new55/evaluator').stdout==sl(e['expected'])
r=list(cf.ThreadPoolExecutor(4).map(one,idx))
print(len(r),'old equal',sum(x[1] for x in r),'new equal',sum(x[2] for x in r)); print([x for x in r if not(x[1] and x[2])][:5])
