"""Historical digest-bound evaluator; no build or current-base claim."""
import fcntl, hashlib, importlib.util,json,os,pathlib,resource,subprocess,sys,tempfile,time
P=pathlib.Path('.'); W=P/'../work'; bound=list((P/'../inputs/dot-deliveries').glob('*0371*/gallery.py'))
assert len(bound)==1
spec=importlib.util.spec_from_file_location('bound_gallery',bound[0]); gallery=importlib.util.module_from_spec(spec);spec.loader.exec_module(gallery)
binary=pathlib.Path(sys.argv[1]).resolve(); lock=pathlib.Path(sys.argv[2])
assert hashlib.sha256(binary.read_bytes()).hexdigest()==gallery.EV_SHA
models={x['key']:x for x in map(json.loads,(P/'LOWER-MODEL.jsonl').read_text().splitlines())}
models.update({x['key']:x for x in map(json.loads,(P/'UPPER-MODEL.jsonl').read_text().splitlines()) if 'counts' in x})
def cap():
    resource.setrlimit(resource.RLIMIT_AS,(2**30,2**30));resource.setrlimit(resource.RLIMIT_FSIZE,(64*2**20,64*2**20))
def run(path,expected,m):
    before=time.monotonic(); data=path.read_bytes(); doc=json.loads(data); sha=hashlib.sha256(data).hexdigest(); assert sha==m['start_sha256']
    with tempfile.TemporaryDirectory(dir=W) as tmp:
        f=pathlib.Path(tmp)/'stdout'; e=pathlib.Path(tmp)/'stderr'
        with lock.open('a') as lk:
            fcntl.flock(lk,fcntl.LOCK_EX)
            try:
                with f.open('wb') as out,e.open('wb') as err:
                    try: rc=subprocess.run([str(binary),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(data))],input=data,stdout=out,stderr=err,timeout=5,preexec_fn=cap).returncode
                    except subprocess.TimeoutExpired:rc='timeout'
            finally:fcntl.flock(lk,fcntl.LOCK_UN)
        b=f.read_bytes();error=e.read_bytes()
        x=dict(key=m['key'],exit=rc,start_sha256=sha,record_bytes=len(b),record_sha256=hashlib.sha256(b).hexdigest(),stderr_bytes=len(error),elapsed=round(time.monotonic()-before,4))
        if rc!=0 or error:
            x.update(status='UNKNOWN',reason='wall timeout' if rc=='timeout' else 'stream cap' if len(b)>=64*2**20 else 'nonzero/stderr',diagnostic=error.decode(errors='replace')[:400])
            return x
        try:
            result,pair,E,msg=gallery.validate_record(b,doc,expected)
            assert result=='SHOWN',(result,msg)
            assert pair==[m['model']['W'],m['model']['C']] and E==m['model']['E'],(pair,E,m['model'])
            x.update(status='MATCH',result=expected,W=pair[0],C=pair[1],E=E)
            if m['key'] in ('S2-valid','W3-valid'):
                # keep compressed text-transport raw sample by exact bytes
                import gzip,base64
                (P/(m['key']+'.record.gz.b64')).write_text(base64.b64encode(gzip.compress(b,mtime=0)).decode()+'\n')
        except (ValueError,KeyError,AssertionError,MemoryError,RecursionError) as ex:
            x.update(status='UNKNOWN',reason='validation mismatch',diagnostic=str(ex)[:400])
        return x
if __name__=='__main__':
    files=sorted(W.glob('*.start.json'))
    if len(sys.argv)>3:files=[p for p in files if p.name.startswith(tuple(sys.argv[3:]))]
    with (P/'NATIVE.jsonl').open('w') as out:
        for p in files:
            name=p.name[:-len('.start.json')]
            if name not in models:continue
            m=models[name];expected='truth.1(⟨⟩)' if 'counts' in m else 'color_result.'+str(m['expected'])+'(⟨⟩)';row=run(p,expected,m)
            out.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n');out.flush()
            print(name,row['status'],row.get('reason',''),row.get('W',''),flush=True)
