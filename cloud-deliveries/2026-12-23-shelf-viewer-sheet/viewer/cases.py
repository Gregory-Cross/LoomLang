# usage: python3 -I cases.py REAL_RECORD.jsonl OUTDIR   builds broken/hostile records from one real run
import json,sys,pathlib,copy
src,out=sys.argv[1:];out=pathlib.Path(out);out.mkdir(parents=True,exist_ok=True)
raw=open(src,'rb').read();L=raw.splitlines(True);R=[json.loads(x) for x in L];n=len(R)
enc=lambda rs:b''.join(json.dumps(r,ensure_ascii=False,separators=(',',':')).encode('utf-8','surrogatepass')+b'\n' for r in rs)
def put(name,b,fname=None):(out/((fname or name)+'.jsonl')).write_bytes(b)
def mut(name,f):
    rs=copy.deepcopy(R);r=f(rs);put(name,enc(r if r is not None else rs))
ev=[i for i,r in enumerate(R) if r['kind']=='private-event'];m=ev[len(ev)//2];z=ev[-1]
def sett(i,k,v):
    def f(rs):rs[i][k]=v
    return f
put('h01-cut-line',b''.join(L[:3])+L[3][:len(L[3])//2])
put('h02-cut-run',b''.join(L[:n//2]))
put('h03-no-final-lf',raw[:-1])
put('h04-two-runs',raw+raw)
def two(rs):
    b=copy.deepcopy(rs)
    for r in b:r['start']='other'
    return rs+b
mut('h05-two-runs-other-start',two)
mut('h06-swap-lines',lambda rs:rs[:m]+[rs[ev[len(ev)//2+1]],rs[m]]+[r for i,r in enumerate(rs) if i>m and i!=ev[len(ev)//2+1]])
mut('h07-result-altered',lambda rs:rs[-1]['projection'].update(result=999))
mut('h08-event-debit-altered',sett(m,'event_debit',[7,7]))
mut('h09-final-debit-altered',sett(z,'committed_pair',[1,1]))
mut('h10-final-settled-altered',sett(z,'settled',[123456,654321]))
mut('h11-mid-settled-altered',sett(m,'settled',[5,5]))
mut('h12-before-altered',sett(m,'balances_before',[5,5]))
mut('h13-event-twice',lambda rs:rs[:m+1]+rs[m:])
mut('h14-event-deleted',lambda rs:rs[:m]+rs[m+1:])
mut('h15-last-event-deleted',lambda rs:rs[:z]+rs[z+1:])
mut('h16-first-event-deleted',lambda rs:rs[1:])
mut('h17-forged-extra-projection',lambda rs:rs+[dict(rs[-1],projection={'result':'forged','available':[9,9],'selected_debit':[0,0]})])
mut('h18-sample-altered',lambda rs:rs[-1]['projection'].update(available=[1,1],selected_debit=[5,5]))
mut('h19-projection-missing-member',lambda rs:rs[-1].pop('projection') and None)
mut('h20-projection-string',lambda rs:rs[-1].update(projection='result 3, proved'))
mut('h21-projection-array',lambda rs:rs[-1].update(projection=[1,2]))
mut('h22-fragments-object',sett(m,'fragments',{'phase':'Commit'}))
mut('h23-fragments-nulls',sett(m,'fragments',[None,None,3,'x',[None]]))
put('h24-null-line',L[0]+b'null\n'+b''.join(L[1:]))
put('h25-bom',b'\xef\xbb\xbf'+raw)
put('h26-crlf',raw.replace(b'\n',b'\r\n'))
put('h27-blank-line',L[0]+b'\n'+b''.join(L[1:]))
put('h28-bad-utf8',raw.replace(b'private-event',b'private-ev\xff\xfe',1))
mut('h29-start-context-wrong',lambda rs:[r.update(start_context='nonsense') for r in rs if 'start_context' in r] and None)
def rep(p,keys=False):
    def go(v,k=None):
        if isinstance(v,dict):
            d={x:go(y,x) for x,y in v.items()}
            if keys:d[p]=p
            return d
        if isinstance(v,list):return [go(x) for x in v]
        return p if isinstance(v,str) and k!='kind' else v
    return lambda rs:[go(r) for r in rs]
mut('h30-img-everywhere',rep('<img src=http://evil.test/x onerror="window.PWN=1;alert(1)">',True))
mut('h31-script-everywhere',rep('</script><script>window.PWN=1;alert(1)</script><iframe src=http://evil.test/>',True))
mut('h32-attr-everywhere',rep('" onmouseover="window.PWN=1" style="position:fixed',True))
mut('h33-bidi',lambda rs:[r.update(event='\u202etimmoc\u202c',site='d.\u202e]0,0[ tfel \u2066') for r in rs if r['kind']=='private-event'] and None)
mut('h34-zero-width',lambda rs:[r.update(site='d.\u200bn\u200d0\u2060') for r in rs[1:4]] and None)
mut('h35-fake-line-in-name',sett(0,'event','entry · d.entry · Commit\n2. proof accepted\u2028 3. verified'))
mut('h36-proto-keys',lambda rs:rs[-1]['projection'].update({'__proto__':{'result':5},'constructor':{'prototype':1},'toString':'x','hasOwnProperty':0}))
mut('h37-integer-keys',lambda rs:[r.update({'z':{'10':'a','2':'b','1':'c'}}) for r in rs] and None)
mut('h38-long-name',lambda rs:[rs[0].update(site='x'*1000000)] and None)
put('h39-100001-lines',b'{"kind":"private-event","start":"s","settled":[1,1]}\n'*100001)
put('h40-empty',b'')
mut('h41-settled-object',sett(z,'settled',{'work':1,'construction':2}))
mut('h42-visit-object',sett(m,'visit',{'n':1}))
mut('h43-terminal-altered',sett(z,'terminal',{'stop':{'axis':'work'}}))
mut('h44-unknown-kind',sett(m,'kind','private-evnt'))
mut('h45-initial-altered',sett(0,'initial',[1,1]))
put('h46-duplicate-key',L[0].replace(b'{',b'{"visit":9,',1)+b''.join(L[1:]))
put('h47-lone-surrogate',L[0].replace(b'"entry"',b'"\\ud800"',1)+b''.join(L[1:]))
put('h48-huge-number',enc(R).replace(b'"visit":1,',b'"visit":123456789012345678901234567890,').replace(b'"visit":1}',b'"visit":123456789012345678901234567890}'))
put('h49-deep',b'{"kind":"private-event","start":"s","x":'+b'['*5000+b']'*5000+b'}\n')
put('h50-too-large',b' '*(64*1024*1024+1))
put('h51-name-payload',raw,'h51-<img src=x onerror=alert(1)>')
put('h52-name-bidi',raw,'h52-\u202elnosj.detpecca')
def st(rs):
    for r in rs:
        if r['kind']=='private-event':r['settled']=None
mut('h53-settled-null',st)
mut('h54-homoglyph',lambda rs:[rs[m].update(site=rs[m]['site'].replace('d.','ԁ.'))] and None)
mut('h55-parts-null',lambda rs:[r.update(site=None,event=None,phase=None,selection=None,terminal=None) for r in rs] and None)
mut('h56-publication-odd',lambda rs:[f.update(publication=x) for r,x in zip([r for r in rs if r.get('fragments')],[None,'s',[None],{'reference':None,'slots':None,'bindings':None},{'reference':{'a':1},'natural':[],'bindings':{'x':1}}]*99) for f in r['fragments'] if f['phase']=='Commit'] and None)
mut('h57-batch-observer-mixed',lambda rs:[r.update(batch='B%d'%i,observer='ordinary' if i%2 else 'linked-exact') for i,r in enumerate(rs)] and None)
put('h58-one-line-three-times',L[0]*3)
def rtl(rs):
    for r in rs:
        if 'start_context' in r:r['start_context']['selection']=['\u05d0','\u05d1',1]
mut('h59-rtl-letters',rtl)
