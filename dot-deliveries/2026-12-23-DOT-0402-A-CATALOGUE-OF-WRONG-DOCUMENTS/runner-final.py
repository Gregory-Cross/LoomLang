"""Bounded test runner for <reader> accepting key observer program-stdin length."""
import argparse,copy,hashlib,json,pathlib,resource,subprocess,tempfile,time,fcntl,sys
P=pathlib.Path(__file__).resolve().parent
def wire(d):return json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()
def mutate(d,c):
    d=copy.deepcopy(d)
    if c['op']=='raw':
        b=wire(d);old=c['old'].encode();new=c['new'].encode()
        assert b.count(old)==1,(c['id'],old,b.count(old));return b.replace(old,new,1),d
    p=c['path'];a=d
    if not p:
        return wire(c['value']),d
    for k in p[:-1]:a=a[k]
    if c['op']=='delete':
        del a[p[-1]]
    else:a[p[-1]]=c['value']
    return wire(d),d
def key(d):
    try:
        k=d.get('fixture_key') or d['batch']+'/'+d['start']
        if type(k)!=str or '\0' in k:return 'CAT/case'
        r=d.get('reading')
        return k+('/'+r if type(r)==str else '')
    except (TypeError,KeyError):return 'CAT/case'
def caps():
    resource.setrlimit(resource.RLIMIT_AS,(2**30,2**30))
    resource.setrlimit(resource.RLIMIT_FSIZE,(2**21,2**21))
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def one(exe,raw,d,obs,k=None,length=None):
    t=time.monotonic()
    with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
        try:
            r=subprocess.run([exe,k or key(d),obs,'program-stdin',str(len(raw) if length is None else length)],input=raw,stdout=o,stderr=e,preexec_fn=caps,timeout=5)
            rc=r.returncode
        except subprocess.TimeoutExpired:rc='timeout'
        o.seek(0);b=o.read();e.seek(0);err=e.read()
    rows=[]
    try:rows=[json.loads(x) for x in b.splitlines()]
    except ValueError:pass
    diag=err.decode('utf8','replace')
    if rc==2 and not b and err:kind='TOOL'
    elif rc==0 and len(rows)==1 and rows[0].get('kind')=='pre-entry':
        r=rows[0]['report'];kind='PRE:'+str(r.get('cause',r.get('detail',r.get('category'))))
    elif rc==0 and rows and b.endswith(b'\n') and rows[-1].get('kind') in ('public-projection','check-reader'):kind='RUN'
    elif rc==0 and rows and b.endswith(b'\n') and rows[-1].get('kind')=='unpriced-boundary':kind='BOUNDARY'
    else:kind='INCOMPLETE'
    return dict(status=kind,exit=rc,stdout_bytes=len(b),stdout_sha256=hashlib.sha256(b).hexdigest(),stderr_bytes=len(err),stderr=diag,seconds=round(time.monotonic()-t,6),record_kinds=[x.get('kind') for x in rows],report=rows[0].get('report') if kind.startswith('PRE:') else None,last=rows[-1] if kind=='RUN' else None)
def mutants(g,n):
    def walk(v,p):
        if p:yield p,'delete',None
        for x in (None,0,'?',[],{}):
            if type(v)!=type(x) or v!=x:yield p,'set',x
        if isinstance(v,dict):
            yield p+['unexpected'],'set',0
            for k,x in v.items():yield from walk(x,p+[k])
        if isinstance(v,list):
            if v:yield p,'set',v+[v[-1]]
            for i,x in enumerate(v):yield from walk(x,p+[i])
    for i,(p,op,v) in enumerate(walk(g,[])):
        yield dict(id=f'MUT-{n}-{i:04d}',base=n,path=p,op=op,value=v)
def run():
    a=argparse.ArgumentParser()
    a.add_argument('reader');a.add_argument('lock');a.add_argument('output');a.add_argument('--mode',choices=['controls','catalogue','mutation','extra'],default='catalogue')
    a.add_argument('--start',type=int,default=0);a.add_argument('--limit',type=int,default=8000)
    args=a.parse_args()
    c=json.loads((P/'CATALOGUE-FINAL.json').read_text());good=c['good']
    if args.mode=='controls':work=[dict(id='GOOD-'+k,base=k,expected=c['good_control_expectations'][k]) for k in good]
    elif args.mode=='catalogue':work=c['cases']
    elif args.mode=='extra':work=c['supplement']
    else:work=[v for k in c['mutation_bases'] for v in mutants(good[k],k)]
    with open(args.output,'w')as o,open(args.lock,'a')as lk:
        fcntl.flock(lk,fcntl.LOCK_EX)
        for i in range(args.start,min(len(work),args.start+args.limit)):
            m=work[i];g=good.get(m.get('base'),{})
            try:b,d=(bytes.fromhex(m['raw_hex']),{}) if 'raw_hex'in m else mutate(g,m) if 'op'in m else (wire(g),g)
            except (KeyError,IndexError,TypeError,AssertionError)as e:
                print(json.dumps({'i':i,'id':m['id'],'generation_error':str(e)}),file=o);continue
            for j,obs in enumerate(('ordinary','linked-exact')):
                r=one(str(pathlib.Path(args.reader).resolve()),b,d,obs,m.get('key'),m.get('length'))
                r.update(i=i,id=m['id'],base=m.get('base'),observer=obs,input_sha256=hashlib.sha256(b).hexdigest(),path=m.get('path'),op=m.get('op'),value=m.get('value'),expected=(m.get('expected') or [None,None])[j])
                print(json.dumps(r,ensure_ascii=False,separators=(',',':')),file=o)
            o.flush()
    print(args.mode,'work',len(work),'ran',args.start,min(len(work),args.start+args.limit))
if __name__=='__main__':run()
