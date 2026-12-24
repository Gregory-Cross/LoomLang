# Generate only independent, ordinary benign controls; no deliberate accounting faults or combined triggers.
import json
from pathlib import Path
out=Path(__file__).parent
starts=[]
def make(name,pool,hi,sites,expect,paid,grant=(10000,10000),more=None,plan=None):
    prog={'entry':'main','definitions':{'main':{'parameters':['x'],'root':'s0','sites':sites}}}
    if more:prog['definitions'].update(more)
    d={'batch':'healthy0645','start':name,'context':{'admission':'A0','admission_map':'M0','build':'B0',
       'descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P0',
       'schedule':plan or 'no-external-interruption','scope':'serial-root'},
       'pool':{'e':['tuple',[]],'none':['case','option',2,0,'e'],**pool},
       'admissions':{'h':hi},'offered':['h'],'builtin_pool':['e','none'],'grant':{'W':grant[0],'C':grant[1]},
       'declarations':[],'program':prog,'selection':['main','s0',1]}
    starts.append({'document':d,'expected':{'ending':expect,'paid':list(paid)}})
def B(x):return max(1,x.bit_length())
def pair(v,w):
    if v==w:return {'v':v},'v'
    return {'v':v,'w':w},'w'
def binary(op,key):
    return {'s0':['prim',op,['s1','s2']],'s1':['local','main.x'],'s2':['literal',key]}
def ret(v):return {'result':v}
for x in range(2,12):
    a=B(x); b=B(1); p=B(2*(a+b+2)); m=max(a,b)
    pool,k=pair(x,1)
    make(f'add-{x}',pool,'v',binary('add',k),ret(x+1),(3+a+b+3*(m+1)+4*p,B(x+1)))
    pool,k=pair(x,2); b=B(2); p=B(2*(a+b+2))
    make(f'mul-{x}',pool,'v',binary('mul',k),ret(x*2),(3+5*(a+b)+8*p+a*b,B(x*2)))
    R=a+4; Q=b+1; K=max(1,a-b+1)
    w=a+b+R+(Q+K+8*p)+(Q+K*(Q+1)+b+R)
    q,r=divmod(x,2)
    make(f'div-{x}',pool,'v',binary('divmod',k),ret(f'⟨{q},{r}⟩'),(3+w,3+B(q)+B(r)))
    make(f'wrong-kind-{x}',{'v':x},'e',binary('mul','v'),ret('option.0(⟨⟩)'),(a+5,0))
    make(f'outside-{x}',{'v':x,'t':['tuple',['v']],'i':1},'t',
         {'s0':['get','s1','s2'],'s1':['local','main.x'],'s2':['literal','i']},ret('option.0(⟨⟩)'),(6,0))
    make(f'unmatched-{x}',{'v':x,'tag':1},'v',{'s0':['call','f',['s1']],'s1':['local','main.x']},
         {'failure':True},(3,0),more={'f':{'parameters':['y'],'rules':[{'patterns':[['con','option',1,[['var','v']]]],'body':'s0'}],'sites':{'s0':['local','f.r0.v']}}})
# Single-condition examples of ordinary stopping; no simultaneous trigger documents.
for where,paid in [('before-quote',(2,0)),('hold',(2,0)),('commit',(5,2))]:
    make('planned-'+where,{'v':1},'v',{'s0':['tuple',['s1']],'s1':['local','main.x']},
         {'stop':{'cause':'reader-request'}},paid,
         plan={'selection':['main','s0',1],'after':where,'cause':'reader-request'})
make('ordinary-work-stop',{'v':1},'v',{'s0':['local','main.x']},{'stop':{'axis':'work'}},(0,0),grant=(0,100))
make('ordinary-construction-stop',{'v':1},'v',{'s0':['tuple',[]]},{'stop':{'axis':'construction'}},(1,0),grant=(100,0))
(out/'HEALTHY-FORECASTS.json').write_text(json.dumps(starts,ensure_ascii=False,separators=(',',':'))+'\n')
