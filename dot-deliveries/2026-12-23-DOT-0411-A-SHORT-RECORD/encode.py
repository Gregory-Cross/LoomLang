"""SR1 canonical writer. Read only complete LF-terminated original lines."""
import base64,json,re,sys
CAP=16*2**20
def b64(b):return base64.b64encode(b).decode('ascii')
def wire(x):return json.dumps(x,separators=(',',':'),ensure_ascii=True).encode()+b'\n'
def head(start):
    tokens=sorted({b64(m.group()) for m in re.finditer(rb'"(?:\\.|[^"\\])*"',start or b'') if len(m.group())>=4})
    return ['SR1',None if start is None else b64(start),tokens]
def line(raw,h):
    if len(raw)>CAP or not raw.endswith(b'\n') or b'\n'in raw[:-1]:raise ValueError('incomplete/line bound')
    ds=[base64.b64decode(x)for x in h[2]]
    hd={}
    for i,s in enumerate(ds):hd.setdefault(s[:4],[]).append((i,s))
    for v in hd.values():v.sort(key=lambda x:(-len(x[1]),x[0]))
    idx={};p=0;tokens=[];literal=bytearray()
    def flush():
        if literal:tokens.append(b64(literal));literal.clear()
    while p<len(raw):
        key=raw[p:p+4];best=0;choice=None
        for i,s in hd.get(key,()):
            if raw.startswith(s,p):
                best=len(s);choice=['h',i];break
        q=idx.get(key)
        if q is not None:
            n=4;lim=min(65535,len(raw)-p)
            while n<lim and raw[q+n]==raw[p+n]:n+=1
            if n>best:best=n;choice=['b',p-q,n]
        if best>=8:flush();tokens.append(choice);step=best
        else:literal.append(raw[p]);step=1
        for t in range(p,p+step):
            old=t-65536
            if old>=0:
                k=raw[old:old+4]
                if idx.get(k)==old:del idx[k]
            if t+4<=len(raw):idx[raw[t:t+4]]=t
        p+=step
    flush()
    compressed=wire(['c',tokens]);plain=wire(['r',b64(raw)])
    return compressed if len(compressed)<len(plain) else plain
if __name__=='__main__':
    source,start=sys.argv[1:3];h=head(None if start=='-' else open(start,'rb').read())
    sys.stdout.buffer.write(wire(h))
    with open(source,'rb')as f:
        for raw in f:sys.stdout.buffer.write(line(raw,h))
