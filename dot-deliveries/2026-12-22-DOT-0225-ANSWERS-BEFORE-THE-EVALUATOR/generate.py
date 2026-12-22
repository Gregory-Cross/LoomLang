"""Frozen property templates -> compact exact JSON documents, no source import."""
import json, copy
from pathlib import Path
def L(x='p'):return ('local',x)
def N(x):return ('literal',x)
def T(*x):return ('tuple',x)
def K(j,x):return ('case','box',j,x)
def P(op,x,y):return ('prim',op,x,y)
def Q(f,*x):return ('call',f,x)
def B(x,y):return ('let',x,y)
def A(x,arms,otherwise=None):return ('case_of',x,'box',arms,otherwise)
def V(x):return ['var',x]
def C(j,*p):return ['con','box',j,list(p)]
def get(x,y):return ('get',x,y)
def length(x):return ('length',x)
def compile_def(d, params, root=None, rules=None):
    sites={}
    def emit(e,env):
        op=e[0]; s='s'+str(len(sites)); sites[s]=None
        if op=='local': z=[op,env[e[1]]]
        elif op=='literal':z=list(e)
        elif op=='tuple':z=[op,[emit(x,env) for x in e[1]]]
        elif op=='call':z=[op,e[1],[emit(x,env) for x in e[2]]]
        elif op=='case':z=[op,e[1],e[2],emit(e[3],env)]
        elif op=='let':z=[op,emit(e[1],env),emit(e[2],{**env,'b':d+'.'+s})]
        elif op=='case_of':z=[op,emit(e[1],env),e[2],[[j,emit(x,{**env,'a':d+'.'+s+'.b'+str(i)})] for i,(j,x) in enumerate(e[3])],None if e[4] is None else emit(e[4],env)]
        elif op=='prim':
            left=emit(e[2],env); right=left if e[3]=='REPEAT' else emit(e[3],env)
            z=[op,e[1],[left,right]]
        else:z=[op,*[emit(x,env) for x in e[1:]]]
        sites[s]=z;return s
    if rules is None:
        end={'root':emit(root,{x:d+'.'+x for x in params})}
    else:
        def variables(p):
            return [p[1]] if p[0]=='var' else [v for r in p[3] for v in variables(r)]
        end={'rules':[{'patterns':p,'body':emit(e,{x:f'{d}.r{i}.{x}' for r in p for x in variables(r)})} for i,(p,e) in enumerate(rules)]}
    return {'parameters':params,'sites':sites,**end}
def doc(i,e,extras=None):
    ident=compile_def('id',['p'],L())
    defs={'main':compile_def('main',['p'],e),'id':ident,**(extras or {})}
    pool={'n0':0,'n3':3,'n9':9,'huge':2**65+3,'seedpair':['tuple',['n3','n9']],'box0':['case','box',2,0,'n3'],'nested':['case','box',2,1,'box0']}
    return {'batch':'DOT0225','start':f'{i:03}', 'context':{'admission':'q0225-pool','admission_map':'q0225-map','build':'unbuilt-paper','descriptors':{'canonical':'E3','hash':'e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e','profile':'a3b-pair'},'export':'b','program':f'p{i:03}','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'H0':'n3'},'offered':['H0'],'grant':{'W':100000,'C':100000},'declarations':[['box',2]],'program':{'entry':'main','definitions':defs},'selection':['main','entry',1],'builtin_pool':['seedpair','box0','nested']}
def ruled(params,r):return compile_def('f',params,rules=r)
base=[
 (L(),None),(N('n9'),None),(T(),None),(K(1,L()),None),
 (P('add',L(),'REPEAT'),None),(P('sub',L(),'REPEAT'),None),(P('compare',L(),'REPEAT'),None),
 (get(N('seedpair'),N('n0')),None),(length(N('seedpair')),None),(B(L(),L('b')),None),
 (Q('id',L()),None),
 (Q('f',N('box0')),{'f':ruled(['p'],[([V('x')],L('x')),([C(0,V('x'))],N('n9'))])}),
 (Q('f',L(),L()),{'f':ruled(['p','q'],[([V('x'),C(1,V('y'))],L('x')),([V('x'),V('y')],T(L('x'),L('y')))])}),
 (Q('f',N('nested')),{'f':ruled(['p'],[([C(1,C(0,V('x')))],L('x')),([V('x')],N('n9'))])}),
 (Q('f',N('box0')),{'f':ruled(['p'],[([C(1,V('x'))],N('n9')),([V('x')],L('x')),([C(0,V('x'))],L('x'))])}),
 (T(Q('f',L()),N('n9')),{'f':ruled(['p'],[([C(0,V('x'))],L('x'))])}),
 (A(N('box0'),[(1,L('a'))],N('n9')),None),
 (A(L(),[(1,L('a'))],N('n9')),None),
 (Q('f',N('box0')),{'f':compile_def('f',['p'],A(L(),[(0,Q('f',K(1,L('a')))),(1,L('a'))]))}),
 (T(T(L()),T(L())),None)
]
# 013–020 keep roots unique; box.1(3) is distinct from rooted nested.
inner=[L(),N('huge'),T(L(),N('n9')),K(1,L()),P('add',L(),N('n9')),P('sub',L(),N('n9')),P('compare',L(),N('n9')),get(N('seedpair'),N('n0')),length(N('seedpair')),Q('id',L())]
for x in inner:
    base += [(T(x),None),(K(1,x),None),(B(x,L('b')),None),(Q('id',x),None),(P('add',x,L()),None),(A(x,[(1,L('a'))],N('n9')),None)]
assert len(base)==80
docs=[doc(i,*a) for i,a in enumerate(base,1)]
def compact(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def write(name,values):
    Path(name).write_text(''.join(compact(x)+'\n' for x in values),encoding='utf-8')
write('BASE-SUFFICIENT-TEMPLATES.jsonl',docs)
# Ten independent pre-entry grounds.
ref=[]
def r(i,d,why,locus):
    d['start']=f'R{i:02}'; ref.append((d,{'id':d['start'],'cause':why,'locus':locus,'records':1,'exit':0,'debit':[0,0]}))
for i,key in enumerate(('W','C'),1):
    d=copy.deepcopy(docs[0]); del d['grant'][key];r(i,d,'missing-required-grant',{'kind':'export','export':'b'})
d=copy.deepcopy(docs[0]); d['admissions']={};r(3,d,'unadmitted-handle',{'kind':'handle','admission_map':'q0225-map','offered':['H0']})
d=copy.deepcopy(docs[0]); d['declarations'].append(['option',2]);r(4,d,'built-in-choice-redeclared',{'kind':'declaration','declaration_position':1})
d=doc(81,K(1,L())); d['program']['definitions']['main']['sites']['s0'][1]='absent';r(5,d,'undeclared-choice',{'kind':'constructor','definition':'main','occurrence':'s0'})
d=doc(82,K(2,L()));r(6,d,'case-number-out-of-range',{'kind':'constructor','definition':'main','occurrence':'s0'})
d=doc(83,A(N('box0'),[(0,N('n3')),(0,N('n9'))],N('n0')));r(7,d,'duplicate-branch-number',{'kind':'occurrence','definition':'main','occurrence':'s0','position':1})
d=doc(84,A(N('box0'),[(0,L('a'))]));r(8,d,'incomplete-case-coverage',{'kind':'occurrence','definition':'main','occurrence':'s0'})
d=doc(85,Q('f',L()),{'f':ruled(['p'],[])});r(9,d,'empty-rule-definition',{'kind':'definition','definition':'f'})
d=doc(86,Q('f',L()),{'f':ruled(['p'],[([V('x'),V('y')],L('x'))])});r(10,d,'rule-head-arity',{'kind':'rule-head','definition':'f','rule':0})
write('REFUSED-STARTS.jsonl',[d for d,x in ref]);write('REFUSED-EXPECTED.jsonl',[x for d,x in ref])
