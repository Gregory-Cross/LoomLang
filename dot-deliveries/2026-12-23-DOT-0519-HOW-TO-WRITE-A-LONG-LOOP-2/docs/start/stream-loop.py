"""Small portable Linux streaming reader for a complete E3 start."""
import hashlib,json,sys,subprocess,resource,threading,re,time
exe,filename=sys.argv[1:]
b=open(filename,'rb').read();s=json.loads(b);h=hashlib.sha256();n=lines=0;paid=result=None;limit=False
resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
p=subprocess.Popen([exe,s['batch']+'/'+s['start'],'ordinary','program-stdin',str(len(b))],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
def send():
    try:p.stdin.write(b);p.stdin.close()
    except BrokenPipeError:pass
def timeout():
    global limit
    limit=True;p.kill()
t=threading.Timer(45,timeout);t.start();threading.Thread(target=send,daemon=True).start()
try:
    while x:=p.stdout.readline(16*1024*1024+1):
        h.update(x);n+=len(x);lines+=1
        if len(x)>16*1024*1024:limit=True;p.kill();break
        if b'"committed_pair"' in x:
            m=re.search(rb'"committed_pair"\s*:\s*(\[[0-9, ]+\])',x)
            if m:paid=json.loads(m[1])
        if b'public-projection' in x:
            d=json.loads(x)
            if d.get('kind')=='public-projection':result=d.get('projection',{}).get('result')
    code=p.wait()
finally:t.cancel()
print(json.dumps({'bytes':n,'lines':lines,'sha256':h.hexdigest(),'paid':paid,'result':result,'exit':code,'limit':limit},ensure_ascii=False))
sys.exit(0 if code==0 and result is not None and not limit else 1)
