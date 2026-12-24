"""One run of program 19 (or 18) by the evaluator, its record counted and not kept. big.py LOOM EV PROGRAM INPUTDATA.json W C SECONDS"""
import sys,json,subprocess,time,resource,threading
loom,ev,prog,data,W,C,secs=sys.argv[1:8]
sys.path.insert(0,loom+'/examples'); import run
sys.set_int_max_str_digits(0); run.MAX_GRANT=10**12
rows=[r for r in run.load((run.ROOT/'catalogue.json').read_bytes()) if r['name'].startswith(prog)]
row=rows[0]; t=run.load((run.ROOT/row['name']/'program.json').read_bytes())
doc,b,_=run.make_start(t,row['kind'],{'data':json.loads(data),'grant':{'W':int(W),'C':int(C)}},row['profile'])
t0=time.time()
import tempfile
f=tempfile.TemporaryFile();f.write(b);f.seek(0)
p=subprocess.Popen([ev+'/evaluator',doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(b))],stdin=f,stdout=subprocess.PIPE,preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_AS,(5<<30,5<<30)))
late=[];k=threading.Timer(float(secs),lambda:(late.append(1),p.kill()));k.start()
n=size=0;last=paid=b''
for l in p.stdout:
    n+=1;size+=len(l);last=l
    if b'"committed_pair"' in l:paid=l
rc=p.wait();k.cancel()
pr=json.loads(paid)['committed_pair'] if paid else None
end=json.loads(last).get('projection') if last.endswith(b'\n') and not late else None
print(json.dumps({'program':row['name'],'data':json.loads(data) if len(data)<60 else data[:60],'grant':[int(W),int(C)],'ending':end and {k:v for k,v in end.items() if k in('result','stop','failure')},'paid':pr,'exact':pr==[int(W),int(C)],'lines':n,'bytes':size,'seconds':round(time.time()-t0,1),'exit':rc,'cut_from_outside':bool(late),'peak_MB':resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss//1024}),flush=True)
