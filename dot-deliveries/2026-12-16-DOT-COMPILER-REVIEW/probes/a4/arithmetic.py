"""Own arithmetic and public/evidence control on two-operand metered starts."""
from ref_probe import invoke,copy,root,json
template=json.loads((root/'b13-author-starts.json').read_text())[0]
def case(x,y,op,profile,cut):
    d=copy.deepcopy(template)
    d.update(start='A4',fixture_key='B13/A4@control')
    d['context']['descriptors']['profile']=profile
    d['context']['program']='A4'
    d['pool']={'v0':x}
    if x!=y: d['pool']['v1']=y
    sites=d['program']['definitions']['d0']['sites']
    sites['n0'][1]=op
    if x==y:sites['n2'][1]='v0'
    bits=lambda x:max(1,x.bit_length())
    a,b=bits(x),bits(y)
    m,p=max(a,b),bits(2*(a+b+2))
    z=x+y if op=='add' else max(0,x-y)
    c=bits(z)
    w=a+b+4*p+2*(m+1)+(m+1 if op=='add' else a)
    d['grant']={'W':3+w-int(cut=='work'),'C':c-int(cut=='construction')}
    return (d['fixture_key']+'/metered',d),w,c,z
def widths(op,x,y):
    bits=lambda x:max(1,x.bit_length())
    return {bits(xi+yi if op=='add' else max(0,xi-yi)) for xi in range(8) for yi in range(8) if bits(xi)==bits(x) and bits(yi)==bits(y)}
def alone(s):return next(iter(s)) if len(s)==1 else None
if __name__=='__main__':
    counts={}; failures=[]
    for profile,op in (('a1-add-pair','add'),('a1-add-pair','sub'),('b13-pair','sub')):
      for x in range(8):
       for y in range(8):
        for cut in [None,'work','construction']:
            pair,w,c,z=case(x,y,op,profile,cut)
            rec=invoke('regular','program',pair,'linked-exact')
            name=f'{profile}/{op}/{cut or "return"}'
            counts[name]=counts.get(name,0)+1
            try:
                assert rec['rc']==0
                e,pj,reader=rec['data'][-3:]
                p=pj['projection']
                assert e['site']=='d0.n0'
                assert p['selected_debit']==([0,0] if cut else [w,c])
                expected=[w-int(cut=='work'),c-int(cut=='construction')] if cut else [0,0]
                assert p['available']==expected
                if not cut: assert p['result']==z and reader['answer']=={'kind':'value','value':z}
                else: assert p['stop']=={'axis':cut} and reader['answer']=={'kind':'unknown','axis':cut}
                if cut=='work':
                    S=widths(op,x,y)
                    assert e['requested']==[w,alone(S)] and e['deficits']==[1,alone({max(0,i-c) for i in S})]
                else: assert e['requested']==[w,c] and e['deficits']==[0,int(bool(cut))]
            except Exception as err: failures.append([name,x,y,repr(err),rec['stderr'][:200]])
    print(json.dumps({'ran':counts,'failures':failures},indent=1))
