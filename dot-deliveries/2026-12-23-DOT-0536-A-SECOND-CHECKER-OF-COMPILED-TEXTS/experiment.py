"""Compare the frozen page-only necessary-condition reader with author checker.
Inputs directory is a verified copy of the explicit public manifest. No execution of C.
"""
import sys, pathlib,json,random,hashlib,collections,importlib.util,re
sys.dont_write_bytecode=True
sys.set_int_max_str_digits(0)
root=pathlib.Path(sys.argv[1])
sys.path[:0]=[str(root/'compiler/m2/machine'),str(root/'cloud-deliveries/2026-12-23-text-checker')]
import a1_emit,textcheck,independent
def h(b):return hashlib.sha256(b).hexdigest()
def starts(x):
    if isinstance(x,list):
        for v in x:yield from starts(v)
    elif isinstance(x,dict):
        if isinstance(x.get('program'),dict) and 'definitions' in x['program'] and isinstance(x.get('context'),dict) and (x['context'].get('descriptors') or {} if isinstance(x['context'].get('descriptors'),dict) else {}).get('profile') in ('a3a-pair','a3b-pair'):
            yield x
        else:
            for v in x.values():yield from starts(v)
    elif isinstance(x,str) and 'a3' in x and 'definitions' in x:
        for s in x.splitlines():
            try:y=json.loads(s)
            except ValueError:continue
            if isinstance(y,(dict,list)):yield from starts(y)
def draw(seed):
    r=random.Random(seed)
    p={'e':['tuple',[]],'none':['case','option',2,0,'e']}
    p.update({f'n{i}':i for i in range(12)})
    # fresh source with explicit parameter, arithmetic, let and calls; all sites unique
    defs={}
    def build(name,depth,allow_call):
        sites={}; count=0
        def make(expr):
            nonlocal count
            count+=1; s=f's{count}';sites[s]=expr;return s
        def walk(d,scope):
            ch=r.randrange(8) if d else 0
            if ch==0:return make(['local',name+'.'+r.choice(scope)]) if r.randrange(2) else make(['literal',f'n{r.randrange(12)}'])
            if ch in (1,2,3):return make(['prim',r.choice(['add','sub','compare']),[walk(d-1,scope),walk(d-1,scope)]])
            if ch==4:return make(['tuple',[walk(d-1,scope) for _ in range(r.randrange(4))]])
            if ch==5:return make(['length',walk(d-1,scope)])
            if ch==6 and allow_call:return make(['call','g',[walk(d-1,scope)]])
            return make(['get',walk(d-1,scope),make(['literal',f'n{r.randrange(4)}'])])
        entry=walk(depth,['p'])
        return {'parameters':['p'],'root':entry,'sites':sites}
    defs['d']=build('d',r.randrange(2,5),True);defs['g']=build('g',2,False)
    # ensure ordinary and tail call shapes included from grammar
    if seed%5==0:defs['d']['sites']['rootcall']=['call','g',[defs['d']['root']]];defs['d']['root']='rootcall'
    return {'batch':'B','start':f'fresh{seed}','pool':p,'builtin_pool':['e','none'],'admissions':{f'n{i}':f'n{i}' for i in range(12)},'offered':[f'n{seed%12}'],'grant':{'W':100000,'C':100000},'declarations':[],'program':{'entry':'d','definitions':defs},'selection':['d',defs['d']['root'],1],'context':{'admission':'A0','admission_map':'M','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'}}
def raw(x):return (json.dumps(x,separators=(',',':'),ensure_ascii=False)+'\n').encode()
def check(x):
    a=raw(x)
    try:b=a1_emit.emit(a,'production')[0]
    except Exception as e:return ['NO EMIT',type(e).__name__,str(e)[:100]],None
    if isinstance(b,str):b=b.encode()
    return [*independent.inspect(b.decode()),*textcheck.check(a,b)],(a,b)
def mutate(b,i):
    t=b.decode()
    if i==0:
        m=re.search(r'(a1_release\([^;\n]*?,)(false|true)(\))',t)
        if m:return (t[:m.start(2)]+('true' if m[2]=='false' else 'false')+t[m.end(2):]).encode(),'release flag'
    if i==1:
        # Prefer tail goto; only valid target if body label exists.
        if 'goto body;' in t:return t.replace('goto body;','goto stop;',1).encode(),'tail goto'
        if 'body:' in t and 'goto stop;' in t:return t.replace('goto stop;','goto body;',1).encode(),'stop goto'
    if i==2:
        m=re.search(r'(\{\s*frame\[)(\d+)(\],\s*frame\[)(\d+)(\])',t)
        if m and m[2]!=m[4]:return (t[:m.start()]+m[1]+m[4]+m[3]+m[2]+m[5]+t[m.end():]).encode(),'pass operands'
    if i==3:
        m=re.search(r'(?m)(\bticket\s+\w+\[)(\d+)(\])',t)
        if m and int(m[2])>0:return (t[:m.start(2)]+str(int(m[2])-1)+t[m.end(2):]).encode(),'capacity proxy'
    if i==4:
        m=re.search(r'(?m)^if\(!a1_project\(r\)\).*$',t)
        if m:return (t[:m.start()]+'(void)0;'+t[m.end():]).encode(),'projection omitted'
    return None
def run():
    allx={}
    for p in sorted((root/'compiler').rglob('*.json*'))+sorted((root/'reference').rglob('*.json*')):
        try:t=p.read_text()
        except UnicodeError:continue
        if 'a3a-pair' not in t and 'a3b-pair' not in t:continue
        for s in ([t] if p.suffix=='.json' else t.splitlines()):
            try:x=json.loads(s)
            except ValueError:continue
            for a in starts(x):allx.setdefault(h(raw(a)),a)
    healthy=[];c=collections.Counter();diff=collections.Counter()
    for label,items in [('stored-start',(allx[k] for k in sorted(allx))),('drawn',(draw(i) for i in range(500)))]:
        for i,x in enumerate(items):
            ans,pair=check(x);c[(label,ans[0],ans[2])]+=1
            if pair:
                a,b=pair
                diff[(label,*ans)]+=1
                if ans[2]=='ACCEPT':healthy.append(pair)
            else:diff[(label,*ans)]+=1
    for k,v in sorted(c.items()):print(v,k)
    print('DETAILED groups')
    for k,v in sorted(diff.items(),key=lambda a:(-a[1],a[0])):print(v,k)
    ordered=sorted(healthy,key=lambda ab:h(b'0536'+ab[1]));seen=set()
    print('FAULTS')
    for i in range(5):
        n=0
        for a,b in ordered:
            z=mutate(b,i)
            if z is None:continue
            bb,kind=z
            if h(bb) in seen:continue
            seen.add(h(bb)); n+=1
            print(i,n,kind,h(a),h(b),h(bb),independent.inspect(bb.decode()),textcheck.check(a,bb))
            if n==10:break
        print('CATEGORY',i,n)
if __name__=='__main__':run()
