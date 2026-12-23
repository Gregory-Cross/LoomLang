import copy,hashlib,json,sys,os,resource,subprocess,tempfile,time,lzma,base64
from collections import Counter
from pathlib import Path
from lister import roots,rootcount,doc
from model import model,MUTANTS
def enc(o):return json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def norm(r,err,rc):
    lines=[json.loads(x) for x in r.splitlines()]
    if rc!=0:return {'class':'diagnostic'} if rc==2 and not lines and err else {'class':'other','rc':rc}
    if not lines:return {'class':'other','rc':rc}
    if lines[0]['kind']=='pre-entry':return {'class':'ground','cause':lines[0]['report']['cause']}
    records=[];p=None
    for x in lines:
        if x['kind']=='private-event':
            term=x['terminal'];s=term.get('stop');s=None if not s else {k:s[k] for k in ('axis','cause') if k in s}
            # Unattempted quote has no deficits of a request.
            records.append(['e',x['site'],x['visit'],x['event'],x['requested'],x['deficits'] if x['requested'] is not None else None,x['event_debit'],x['balances_before'],x['settled'],'commit' in term,s])
        elif x['kind']=='private-structure':
            v=x.get('visit');sel=x.get('selection')
            if type(sel)is dict:sel=sel['kind']+(':'+str(sel['position']) if sel['kind']=='branch' else '')
            records.append(['s',x['site'],x['transition'],v,sel])
        elif x['kind']=='public-projection':p=x['projection']
    return {'class':'run','records':records,'projection':p}
def plan():
    for n in range(1,5):
        for i,ast in enumerate(roots(n)):
            k=f'n{n}-{i:05d}';d=doc(ast,k)
            yield n,k,ast,d,('ordinary','linked-exact')
            if n<=2:
                m=model(d,'ordinary'); events=[v for v in m['records'] if v[0]=='e']
                W,C=[sum(v[6][j] for v in events) for j in range(2)]
                for w in range(W+2):
                    for c in range(C+2):
                        x=copy.deepcopy(d);x['grant']={'W':w,'C':c};yield n,k+f'-G{w}-{c}',ast,x,('ordinary','linked-exact')
                for v in events:
                    for a in ('before-quote','hold','commit'):
                        x=copy.deepcopy(d);x['context']['schedule']={'selection':v[1].split('.')+[v[2]],'after':a,'cause':'test'};x['selection']=v[1].split('.')+[v[2]]
                        yield n,k+f'-S{v[1]}-{v[2]}-{a}',ast,x,('ordinary','linked-exact')
            if i==0:
                for mode in ('missing-W','missing-C','zero','unknown'):
                    x=copy.deepcopy(d)
                    if mode.startswith('missing'):del x['grant'][mode[-1]]
                    elif mode=='zero':x['selection'][-1]=0
                    else:x['selection'][1]='absent'
                    yield n,k+'-'+mode,ast,x,('ordinary','linked-exact')
            if any(v[0]=='case_of' for f in d['program']['definitions'].values() for v in f['sites'].values()) or 'f' in d['program']['definitions'] and 'rules'in d['program']['definitions']['f']:
                x=copy.deepcopy(d);x['context']['descriptors']['profile']='a3a-pair';yield n,k+'-profile',ast,x,('ordinary','linked-exact')
    for n,ast in [(1,('unknown',)),(2,('case2',('lit',0)))]:
        k='fault-'+ast[0];yield n,k,ast,doc(ast,k),('ordinary','linked-exact')
def readplan():
    out=[]
    for n,k,ast,d,oo in plan():
        d['start']=k;d['context']['program']=k
        for obs in oo:out.append((n,k,ast,d,obs))
    return out
def capture(exe,d,obs):
    with tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as g:
        try:
            p=subprocess.run([str(exe),d['batch']+'/'+d['start'],obs,'program',json.dumps(d,ensure_ascii=False,separators=(',',':')).encode().hex()],stdout=f,stderr=g,timeout=3,close_fds=False)
            rc=p.returncode;error=None if rc>=0 else 'signal'
        except subprocess.TimeoutExpired:rc=None;error='timeout'
        f.seek(0);g.seek(0);a=f.read(8000001);b=g.read(8000001)
        if len(a)>8000000 or len(b)>8000000:error='stream-cap'
    return a,b,rc,error
def main():
    exe=Path(sys.argv[1]).resolve(); folder=Path(sys.argv[2]);folder.mkdir(exist_ok=True)
    allp=readplan();print('plan',len(allp),flush=True)
    i0,i1=map(int,sys.argv[3:5])
    if i0==0:
        (folder/'plan.jsonl.xz').write_bytes(lzma.compress(b'\n'.join(enc(v) for v in allp)+b'\n',preset=1))
    resource.setrlimit(resource.RLIMIT_AS,(1073741824,)*2);resource.setrlimit(resource.RLIMIT_FSIZE,(8000001,)*2);resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    with lzma.open(folder/f'raw-{i0}.xz','wb',preset=1) as rf, (folder/f'counts-{i0}.jsonl').open('wb') as lf:
        for ix,(n,k,ast,d,obs) in enumerate(allp[i0:i1],i0):
            try:expected=model(d,obs)
            except Exception as e:expected={'class':'model-error','error':repr(e)}
            a,b,rc,error=capture(exe,d,obs)
            try:actual=norm(a,b,rc)
            except Exception as e:actual={'class':'parse-error','error':repr(e)}
            row={'i':ix,'n':n,'key':k,'observer':obs,'rc':rc,'error':error,'match':not error and actual==expected,'actual_class':actual['class'],'expected_class':expected['class'],'sha256':hashlib.sha256(a).hexdigest()}
            if not row['match']:row.update(actual=actual,expected=expected,diagnostic=b.decode(errors='replace'))
            lf.write(enc(row)+b'\n');rf.write(enc([ix,base64.b64encode(a).decode(),base64.b64encode(b).decode(),rc,error])+b'\n')
    print('done',i0,min(i1,len(allp)),flush=True)
if __name__=='__main__':main()
