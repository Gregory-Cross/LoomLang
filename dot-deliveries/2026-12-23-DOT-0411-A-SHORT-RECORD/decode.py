"""SR1 strict reader; independently reconstruct a complete line from head alone."""
import base64,json,sys
from encode import head,line,wire,CAP
def un64(s):
    if type(s)is not str:raise ValueError('base64 type')
    try:b=base64.b64decode(s,validate=True)
    except Exception:raise ValueError('base64')
    if base64.b64encode(b).decode()!=s:raise ValueError('noncanonical base64')
    return b
def readhead(raw):
    if not raw.endswith(b'\n')or len(raw)>4*CAP:raise ValueError('incomplete head')
    v=json.loads(raw)
    if type(v)is not list or len(v)!=3 or v[0]!='SR1':raise ValueError('head')
    expected=head(None if v[1] is None else un64(v[1]))
    if wire(expected)!=raw:raise ValueError('noncanonical head')
    return v
def decode(raw,h):
    if not raw.endswith(b'\n') or len(raw)>2*CAP:raise ValueError('incomplete short line')
    v=json.loads(raw)
    if type(v)is not list or len(v)!=2:raise ValueError('line envelope')
    out=bytearray()
    if v[0]=='r':out.extend(un64(v[1]))
    elif v[0]=='c'and type(v[1])is list:
        for t in v[1]:
            if type(t)is str:out.extend(un64(t))
            elif type(t)is list and len(t)==2 and t[0]=='h' and type(t[1])is int and 0<=t[1]<len(h[2]):out.extend(un64(h[2][t[1]]))
            elif type(t)is list and len(t)==3 and t[0]=='b' and type(t[1])is int and type(t[2])is int and 0<t[1]<=len(out) and 0<t[2]<=65535:
                if len(out)+t[2]>CAP:raise ValueError('expansion bound')
                # Equivalent to bytewise overlapping copying, chunk at distance.
                dist,n=t[1:];chunk=bytes(out[-dist:]);out.extend((chunk*((n+dist-1)//dist))[:n])
            else:raise ValueError('token')
            if len(out)>CAP:raise ValueError('expansion bound')
    else:raise ValueError('line kind')
    b=bytes(out)
    if line(b,h)!=raw:raise ValueError('noncanonical short line')
    return b
if __name__=='__main__':
    with open(sys.argv[1],'rb')as f:
        h=readhead(f.readline())
        for raw in f:sys.stdout.buffer.write(decode(raw,h))
