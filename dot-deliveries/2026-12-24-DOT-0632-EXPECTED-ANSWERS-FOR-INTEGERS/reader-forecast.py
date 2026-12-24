import csv, json, pathlib, re, hashlib
D=pathlib.Path(__file__).parent
P=D.parent/'reader-pack'
for line in (P/'FREEZE.sha256').read_text().splitlines():
    sha,f=line.split()
    assert hashlib.sha256((P/f).read_bytes()).hexdigest()==sha

def width(x): return max(1,abs(x).bit_length())
def parse(s):
    if s=='T()': return ('tuple',0)
    if s=='none': return ('case',0)
    if s=='-': return None
    m=re.fullmatch(r'([IN])\((0|[1-9][0-9]*|-[1-9][0-9]*)\)',s)
    if not m: raise ValueError('token')
    k,x=m.groups(); x=int(x)
    if k=='N' and x<0: raise ValueError('negative natural')
    return k,x

def h(o):
    k,v=o
    return {'I':lambda:width(v)+1,'N':lambda:width(v),'tuple':lambda:v,'case':lambda:1}[k]()

def i(x): return f'I({x})'
def n(x): return f'N({x})'
def quote(op, operands, choice):
    expected={'int':('N',),'nat':('I',),'ineg':('I',),'ishl':('I','N'),'ishr':('I','N')}.get(op,('I','I'))
    if tuple(o[0] for o in operands)!=expected:
        return 'none',1+sum(map(h,operands)),0,True,None,None
    x=operands[0][1]; y=operands[1][1] if len(operands)==2 else None
    a=width(x); b=width(y) if y is not None else 0; m=max(a,b); p=width(4*(a+b+2))
    known=False; lower=2
    if op in ('iadd','isub'):
        v=x+y if op=='iadd' else x-y
        ans=i(v); R=m+2; T=8*p; G=4*(m+1)+2; C=width(v)+1
    elif op=='imul':
        v=x*y; ans=i(v); R=a+b+1; T=a+b+8*p; G=a*b+2*(a+b)+2; C=width(v)+1
    elif op=='icmp':
        ans=f'order.{0 if x<y else 2 if x>y else 1}(T())'; R=2; T=4*p; G=1 if (x<0)!=(y<0) or a!=b else 2*m+1; C=2; known=True
    elif op=='idiv':
        if not y:
            R=0 if choice=='A' else 3; T=0; G=1; C=R; known=True
            ans='none' if choice=='A' else f'T(I(0),{i(x)})'
        else:
            r=x%abs(y); q=(x-r)//y
            assert x==q*y+r and 0<=r<abs(y)
            ans=f'T({i(q)},{i(r)})'; R=a+b+5; T=R+2*(b+1)+8*p; G=4*a*(b+1)+6*(a+b+1); C=width(q)+width(r)+5; lower=7
    elif op in ('iand','ior','ixor'):
        v={'iand':lambda:x&y,'ior':lambda:x|y,'ixor':lambda:x^y}[op](); ans=i(v)
        R=m+2; T=3*(m+1)+8*p; G=8*(m+1)+4; C=width(v)+1
    elif op=='ishl':
        v=x<<y; ans=i(v)
        if x==0: R=2; T=4*p; G=1; C=2; known=True
        else: R=a+(1<<b); T=4*width(4*(R+2)); G=b+R+1; C=a+y+1
    elif op=='ishr':
        v=x//(1<<y); ans=i(v); R=a+1; T=a+4*p; G=4*a+2*b+2; C=width(v)+1
    elif op in ('ineg','int'):
        ans=i(-x if op=='ineg' else x); R=a+1; T=4*p; G=a+1; C=a+1; known=True
    elif op=='nat':
        known=True
        if x>=0: ans=n(x); R=a; T=4*p; G=a; C=a
        else: ans='none'; R=0; T=0; G=2; C=0
    else: raise ValueError(op)
    assert C<=R
    return ans,a+b+R+T+G,C,known,lower,R

results=[]
for row in csv.DictReader((P/'CASES.tsv').open(),delimiter='\t'):
    id,op,sx,sy,grant=[row[k] for k in ('id','op','x','y','grant')]
    try:
        operands=[parse(sx)] if sy=='-' else [parse(sx),parse(sy)]
    except ValueError:
        results.append(dict(id=id,choice='-',answer=None,W=None,C=None,disposition='pre-entry refusal',remaining=None,deficit_W=None,deficit_C=None,C_known=None,committed=[0,0]))
        continue
    choices=['A','B'] if op=='idiv' and operands[1]==('I',0) else ['-']
    for choice in choices:
        ans,W,C,known,lower,R=quote(op,operands,choice)
        rem=dW=dC=None
        if grant=='-':
            disp='commit'; committed=[W,C]
        else:
            gw,gc=map(int,grant[1:-1].split(','))
            if gw<W:
                disp='work stop'; rem=[gw,gc]; dW=W-gw; dC=max(C-gc,0) if known else [max(lower-gc,0),max(R-gc,0)]; committed=[0,0]
            elif gc<C:
                disp='construction stop'; rem=[gw,gc]; dW=0; dC=C-gc; committed=[0,0]
            else:
                disp='commit'; rem=[gw-W,gc-C]; committed=[W,C]
        results.append(dict(id=id,choice=choice,answer=ans,W=W,C=C,disposition=disp,remaining=rem,deficit_W=dW,deficit_C=dC,C_known=known,committed=committed))
assert len(results)==124 and len(set(r['id'] for r in results))==120
(D/'FORECAST.json').write_text(json.dumps(results,indent=2)+'\n')
def cell(x): return '-' if x is None else json.dumps(x,separators=(',',':')) if not isinstance(x,str) else x
with (D/'FORECAST.tsv').open('w') as f:
    w=csv.writer(f,delimiter='\t',lineterminator='\n')
    w.writerow(results[0].keys())
    w.writerows([cell(v) for v in r.values()] for r in results)
print('124 alternative-specific forecasts for 120 case ids')
