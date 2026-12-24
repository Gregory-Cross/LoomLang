import json,hashlib,sys,subprocess,time,resource
from pathlib import Path
from check_accounting import check,Incomplete

class Capped:
    def __init__(self,f): self.f=f; self.bytes=0
    def readline(self,n):
        data=self.f.readline(n);self.bytes+=len(data)
        if self.bytes>1100000000: raise Incomplete('stream cap')
        return data

def main():
    executable,source,amount,answer=sys.argv[1:]
    x=json.loads(Path(source).read_bytes())
    x['context']['descriptors']['profile']='a4-pair'
    if amount!='same':x['pool']['a']=int(amount)
    data=json.dumps(x,separators=(',',':')).encode()
    key=x['batch']+'/'+x['start']
    expected=None if answer=='none' else int(answer)
    t=time.monotonic()
    p=subprocess.Popen([executable,key,'ordinary','program-stdin',str(len(data))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    p.stdin.write(data);p.stdin.close()
    stream=Capped(p.stdout)
    try:
        out=check(stream,[x['grant']['W'],x['grant']['C']],expected)
        code=p.wait()
        out['exit']=code
        if code!=0:out['status']='INCOMPLETE EXIT'
    except (Incomplete,ValueError,TypeError):
        p.terminate();p.wait()
        out={'status':'INCOMPLETE OR UNSUPPORTED','bytes_read':stream.bytes,'exit':p.returncode}
    out.update(name=Path(source).name,amount=amount,start_sha256=hashlib.sha256(data).hexdigest(),seconds=round(time.monotonic()-t,6),checker_peak_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print(json.dumps(out,sort_keys=True),flush=True)
if __name__=='__main__':main()
