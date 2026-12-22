"""Own tiny starts; no project code. 15 paper controls and funded monotonicity."""
import copy,json
from evaluator_corrected import evaluate
BASE={'batch':'paper','start':'let-tuple','context':{'schedule':'no-external-interruption'},'pool':{'v':1,'T':['tuple',['v']]},'admissions':{'h':'v'},'offered':['h'],'grant':{'W':5,'C':1},'declarations':[],'builtin_pool':['T'],
'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'root':'l','sites':{'l':['let','t','b'],'t':['tuple',['x']],'x':['local','d.p'],'b':['local','d.l']}}}},'selection':['d','t',1]}
# Root T explicitly, so the identical tuple's content is definitely seeded.
def start(w,c,after=None):
    d=copy.deepcopy(BASE);d['grant']={'W':w,'C':c}
    if after:d['context']['schedule']={'selection':['d','t',1],'after':after,'cause':'paper-marker'}
    return d
def assert_record(d,paid,left,end,selected,available,operation=None,deficits=None,held=None):
    r=evaluate(d);assert r['paid']==paid,(r['paid'],paid)
    assert r['remaining']==left and r['end']['kind']==end
    assert r['linked-exact']['selected_debit']==selected and r['linked-exact']['available']==available
    ev=[x for x in r['trace'] if x['kind']=='event']
    if operation is not None:assert ev[-1]['operation']==operation
    if deficits is not None:assert ev[-1]['deficits']==deficits
    if held is not None:assert ev[-1]['stop']['outstanding_at_stop']==held
    assert all(min(x['post'])>=0 for x in ev)
    return r
def arith(x,y,op,w,c):
    d=copy.deepcopy(BASE)
    d['start']='arith'
    d['pool']={'x':x};d['builtin_pool']=[]
    right='x' if x==y else 'y'
    if x!=y:d['pool']['y']=y
    d['admissions']={'h':'x'};d['grant']={'W':w,'C':c};d['selection']=['d','r',1]
    d['program']['definitions']['d'].update(root='r',sites={'r':['prim',op,['a','b']],'a':['literal','x'],'b':['literal',right]})
    return d
def run():
    cases=0
    # 1. exact hard case construction-only shortfall: two earlier payments.
    r=assert_record(start(5,1),[2,0],[3,1],'cut',[0,0],[3,1],'tuple',[0,1])
    assert r['end']['axis']=='construction' and not any(x['kind']=='let-extension' for x in r['trace']);cases+=1
    # 2. both short, work primary.
    r=assert_record(start(4,1),[2,0],[2,1],'cut',[0,0],[2,1],'tuple',[1,1]);assert r['end']['axis']=='work';cases+=1
    # 3. fully affordable with preexisting content: formation still billed in full.
    r=assert_record(start(6,2),[6,2],[0,0],'returned',[3,2],[1,0],'local')
    t=next(x for x in r['trace'] if x.get('operation')=='tuple')
    assert t['interned'] and t['result_name']==['pool','T'] and r['end']['name']==['pool','T'];cases+=1
    # 4. funded tuple, body local cut. Selected sample is earlier commit.
    r=assert_record(start(5,2),[5,2],[0,0],'cut',[3,2],[0,0],'local',[1,0]);assert any(x['kind']=='let-extension' for x in r['trace']);cases+=1
    # 5–7. Known hooks at same tuple: before quote, full hold, commit.
    r=assert_record(start(6,2,'before-quote'),[2,0],[4,2],'host-stop',[0,0],[4,2],'tuple',held=[0,0])
    assert r['trace'][-1]['requested'] is None and not r['trace'][-1]['fragments'];cases+=1
    r=assert_record(start(6,2,'hold'),[2,0],[4,2],'host-stop',[0,0],[4,2],'tuple',held=[3,2])
    assert r['trace'][-1]['releases']==[[3,2]] and 'Stage' not in r['trace'][-1]['fragments'];cases+=1
    r=assert_record(start(6,2,'commit'),[5,2],[1,0],'host-stop',[3,2],[1,0],'tuple',held=[0,0])
    assert r['trace'][-1]['interned'] and not any(x['kind']=='let-extension' for x in r['trace']);cases+=1
    # 8. Add width singleton at work refusal, exact request known by header.
    r=assert_record(arith(4,4,'add',40,3),[3,0],[37,3],'cut',[0,0],[37,3],'add',[1,1])
    ev=r['trace'][-1];assert ev['requested']==[38,4] and ev['width_evidence']['S']==[4,4] and not ev['holds'] and 'Size' not in ev['fragments'];cases+=1
    # 9. Equal width one, unknown result size but exact zero deficit.
    r=assert_record(arith(0,1,'add',26,2),[3,0],[23,2],'cut',[0,0],[23,2],'add',[1,0])
    ev=r['trace'][-1];assert ev['requested']==[24,None] and ev['width_evidence']['S']==[1,2] and ev['width_evidence']['exact_width'] is None;cases+=1
    # 10. Enough work, zero construction causes actual measurement then release.
    r=assert_record(arith(0,1,'add',27,0),[3,0],[24,0],'cut',[0,0],[24,0],'add',[0,1]);assert r['trace'][-1]['measured_width']==1 and r['trace'][-1]['releases']==[[24,0]];cases+=1
    # 11. Sub b>a: exact zero by width, work still needs full tariff.
    # a=1,b=2,p=4,w=1+2+1+16+6=26; initial W=28 => pre 25.
    r=assert_record(arith(0,2,'sub',28,0),[3,0],[25,0],'cut',[0,0],[25,0],'sub',[1,1]);assert r['trace'][-1]['requested']==[26,1];cases+=1
    # 12. Pre-entry report no projection (ground already classified); multiple separate.
    d=start(0,0);ground={'category':'configuration','cause':'missing-required-grant'}
    assert evaluate(d,grounds=[ground])=={'pre-entry':ground,'observer':'ordinary','trace':[]}
    assert evaluate(d,grounds=[ground,{'category':'admission','cause':'unadmitted-handle'}])=={'diagnostic':{'count':2},'trace':[]};cases+=2
    # 14. A valid selection visit never reached buys zero and final pair.
    d=start(8,3);d['selection']=['d','t',2]
    r=assert_record(d,[6,2],[2,1],'returned',[0,0],[2,1]);cases+=1
    # 15. Repeated literal of same node still two paid events in two positions (different written sites).
    r=assert_record(arith(4,4,'add',41,4),[41,4],[0,0],'returned',[38,4],[0,0]);assert r['trace'][-1]['operands'][0][0]==r['trace'][-1]['operands'][1][0] and r['trace'][-1]['operands'][0][1]!=r['trace'][-1]['operands'][1][1];cases+=1
    # Larger enough grants preserve all non-balance information and debits for one composition.
    baseline=evaluate(start(6,2)); count=0
    def invariant(r):
        return (r['end'],[(e.get('operation'),e.get('locus'),e.get('debit'),e.get('effect'),e.get('result_name'),e.get('interned'),e.get('ordinal')) for e in r['trace']],r['ordinary'],r['paid'])
    for w in range(6,17):
        for c in range(2,13):
            r=evaluate(start(w,c))
            assert invariant(r)==invariant(baseline)
            assert r['remaining']==[w-6,c-2] and r['linked-exact']['available']==[w-5,c-2]
            count+=1
    print('paper controls',cases,'pass; funded monotonic pairs',count,'pass; assertions under 1 GiB; no native')
if __name__=='__main__':run()
