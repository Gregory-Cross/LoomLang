import json, random, pathlib, hashlib, sys
def enc(x): return json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()+b'\n'
def generate(i):
    rng=random.Random(335000+i); x,y=rng.sample(range(1,21),2)
    m=i//20; pool={'x':x,'y':y}; sites={}; body=''; f=[]
    def add(*args):
        n='s'+str(len(sites)+1); sites[n]=list(args); return n
    def lit(n): return add('literal',n)
    def prim(op,a,b): return add('prim',op,[a,b])
    def calc(): return prim('add',lit('x'),lit('y'))
    def tup(*children): return add('tuple',list(children))
    def make(slots=()):
        name=['formed',len(f)+1]; f.append({'name':name,'slots':list(slots)});return name
    def formed1(): return ['formed',1]
    schedule='no-external-interruption'; W,C=10000,1000; builtin=[]; defs={}
    if m==0:
        a,b=calc(),calc(); a1,b1=make(),make();body=tup(a,b);make([a1,b1])
    elif m==1:
        pool['sum']=x+y;body=calc();make()
    elif m==2:
        pool['zero']=0; body=prim('sub',lit('x'),lit('x'));make()
    elif m==3:
        pool['empty']=['tuple',[]];builtin=['empty'];a,b=tup(),tup();a1,b1=make(),make();body=tup(a,b);make([a1,b1])
    elif m==4:
        pool['empty']=['tuple',[]];pool['none']=['case','option',2,0,'empty'];builtin=['none']
        body=add('case','option',0,lit('empty'));make(['empty'])
    elif m==5:
        body=add('length',lit('x'))
    elif m==6:
        a,b=prim('compare',lit('x'),lit('y')),prim('compare',lit('x'),lit('y')); a1,b1=make([['builtin','empty-tuple']]),make([['builtin','empty-tuple']]);body=tup(a,b);make([a1,b1])
    elif m==7:
        pool['empty']=['tuple',[]];pool['zero']=0;body=add('length',lit('empty'));make()
    elif m==8:
        pool['one']=1
        if x==1:pool.pop('one');idx='x'
        elif y==1:pool.pop('one');idx='y'
        else:idx='one'
        t=tup(calc(),calc());a1,b1=make(),make();make([a1,b1]);body=add('get',t,lit(idx))
    elif m==9:
        a=calc();ln='s'+str(len(sites)+1);sites[ln]=None
        b=tup(add('local','main.'+ln),add('local','main.'+ln));sites[ln]=['let',a,b];body=ln
        a1=make();make([a1,a1])
    elif m==10:
        body=add('call','id',[calc()]);make();defs['id']={'parameters':['p'],'sites':{'v':['local','id.p']},'root':'v'}
    else:
        a=calc();a1=make();body=tup(a)
        if m==11:schedule={'selection':['main',body,1],'after':'before-quote','cause':'scheduled-test'}
        elif m==12:schedule={'selection':['main',body,1],'after':'hold','cause':'scheduled-test'}
        elif m==13:
            schedule={'selection':['main',body,1],'after':'commit','cause':'scheduled-test'};make([a1])
        else:
            C=(x+y).bit_length() # paid arithmetic, no tuple construction remains
    doc={'batch':'D0335','start':f'R{i:03d}','context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':f'P{i}','schedule':schedule,'scope':'serial-root'},'pool':pool,'admissions':{'offer':'x'},'offered':['offer'],'grant':{'W':W,'C':C},'declarations':[],'program':{'entry':'main','definitions':{'main':{'parameters':['p'],'sites':sites,'root':body},**defs}},'selection':['main',body,1],'builtin_pool':builtin}
    return doc,f
if __name__=='__main__':
    q=pathlib.Path(sys.argv[1])
    with (q/'DRAWN.jsonl').open('wb') as d,(q/'HAND-NAMES.jsonl').open('wb') as h:
        for i in range(300):
            doc,f=generate(i);d.write(enc(doc));h.write(enc({'start':doc['start'],'motif':i//20,'formation':f}))
