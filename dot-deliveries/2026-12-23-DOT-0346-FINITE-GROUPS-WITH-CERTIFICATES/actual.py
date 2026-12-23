import hashlib,json,resource,subprocess,tempfile,fcntl,sys,pathlib,gzip,base64
from group_checker import document
from panel import payload
P=pathlib.Path
def sha(b):return hashlib.sha256(b).hexdigest()
def limits():
    resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,((64<<20)+1,(64<<20)+1));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def read(f,parse=False):
    f.seek(0);h=hashlib.sha256();n=0;last=None;paid=[0,0];events=0;proj=0;valid=True
    for line in f:
        h.update(line);n+=len(line)
        if parse and valid:
            try:
                assert line.endswith(b'\n');r=json.loads(line);last=r
                if r['kind']=='private-event':
                    paid=[a+b for a,b in zip(paid,r['event_debit'])];assert paid==r['committed_pair'];events=r['committed_prefix_after']
                if r['kind']=='public-projection':proj+=1
            except Exception:valid=False
    return dict(sha256=h.hexdigest(),bytes=n,paid=paid,events=events,last=last,projections=proj,valid=valid)
def main():
    exe,lock=sys.argv[1:]
    assert sha(P(exe).read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
    G=json.loads(P('GROUPS.json').read_text())
    rr={r['id']:r for r in map(json.loads,P('DATA.jsonl').read_text().splitlines())}
    models={r['id']:r for r in map(json.loads,P('MODEL.jsonl').read_text().splitlines())}
    keys=['C1-iso-0','C1-iso-1','C2-iso-0','C2-iso-1','C3-iso-0','C3-iso-1','C4-iso-0','C4-iso-1','V4-iso-0','V4-iso-1','C4--V4-0','C4--V4-1','C6--S3-1','loop10','loop10-gen','quasi5','cell-0','map-0','count-1']
    for key in keys:
        r=rr[key];m=models[key];raw=(json.dumps(document(payload(G,r),key),separators=(',',':'))+'\n').encode()
        with open(lock,'a+b') as lk,tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
            fcntl.flock(lk,fcntl.LOCK_EX);fault=None;code=None
            try:code=subprocess.run([exe,'DOT0346/'+key,'ordinary','program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=4,preexec_fn=limits).returncode
            except subprocess.TimeoutExpired:fault='timeout'
            fcntl.flock(lk,fcntl.LOCK_UN)
            out,err=read(o,True),read(e)
            if out['bytes']>64<<20 or err['bytes']>64<<20:fault='stream-cap'
            if code is not None and code<0:fault='signal '+str(-code)
            result=out['last'].get('projection',{}).get('result') if out['last'] else None
            want={'iso':'isomorphic.0(⟨⟩)','noniso':'nonisomorphic.0(⟨⟩)','refused':'truth.0(⟨⟩)'}[m['result']]
            # malformed inputs may produce option.none: no positive proof.
            resultok=result==want or (m['result']=='refused' and result=='option.0(⟨⟩)')
            good=(not fault and code==0 and out['valid'] and out['projections']==1 and out['paid']==[m['W'],m['C']] and out['events']==m['E'] and resultok)
            row=dict(id=key,match=good,expected=want,result=result,exit=code,fault=fault,input_sha256=sha(raw),stdout=out,stderr=err)
            with P('ACTUAL.jsonl').open('a') as f:f.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n')
            if good and key in ('C1-iso-1','cell-0'):
                o.seek(0);blob=base64.b64encode(gzip.compress(o.read(),mtime=0)).decode()
                if len(blob)<110000:P('capture-'+key+'.gz.b64').write_text(blob+'\n');P('start-'+key+'.json').write_bytes(raw)
            print(key,good,code,fault,result,flush=True)
            if not good and not fault:
                e.seek(0);print(e.read(500).decode(errors='replace'),flush=True)
if __name__=='__main__':main()
