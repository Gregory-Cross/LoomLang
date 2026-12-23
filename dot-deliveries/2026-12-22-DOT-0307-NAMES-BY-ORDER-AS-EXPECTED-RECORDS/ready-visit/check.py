import copy, json, pathlib, sys
from model_original import Machine as Original
from model_ready import Machine as Ready
P=pathlib.Path('.')
d={'batch':'D0307','start':'Nested-ready-visit','context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'pool':{'e':['tuple',[]],'z':['case','c',2,0,'e'],'o':['case','c',2,1,'e'],'one':1},'admissions':{'offer':'z'},'offered':['offer'],'grant':{'W':14,'C':4},'declarations':[['c',2]],'program':{'entry':'main','definitions':{'main':{'parameters':['x'],'sites':{'u':['local','main.x'],'c':['call','f',['u']]},'root':'c'},'f':{'parameters':['p'],'sites':{'t':['tuple',['a']],'a':['case_of','x','c',[[0,'r'],[1,'v']],None],'x':['local','f.p'],'r':['call','f',['b']],'b':['literal','o'],'v':['literal','one']},'root':'t'}}},'selection':['f','t',1],'builtin_pool':[]}
def sig(cls,d):
    a,_=cls(d,'old').run()
    rows=[r for r in a['rows'] if r.get('loc',[])[:2]==['f','t']]
    return {'events':[{'loc':r['loc'],'activation':r['activation'],'prefix':r['prefix'],'pre':r['pre'],'debit':r['debit'],'terminal':r['terminal'],'result':r.get('result'),'phase':r.get('phase'),'held':r.get('held')} for r in rows], 'selected':a['selected'],'committed':a['committed'],'available':a['available'],'end':a['end']}
def main():
    out=[]
    for phase in ('none','before-quote','hold','commit'):
        z=copy.deepcopy(d)
        if phase!='none':z['context']['schedule']={'selection':['f','t',1],'after':phase,'cause':'test-stop'}
        o=sig(Original,z);r=sig(Ready,z);out.append({'phase':phase,'document':z,'original':o,'ready':r})
        e=o['events'];f=r['events'];assert e[0]['loc'][2]==2 and f[0]['loc'][2]==1 and e[0]['activation']==f[0]['activation']==3
        if phase=='none':
            assert o['available']==r['available']==[0,0] and o['selected']==[[3,2],[0,0]] and r['selected']==[[3,2],[3,2]]
        else:
            assert o['committed']==(10 if phase=='commit' else 9) and r['committed']==(9 if phase=='commit' else 8)
    print(json.dumps(out,indent=2))
    matches=0;diff=[]
    src=pathlib.Path(sys.argv[1])
    for ln in src.read_text().splitlines():
        doc=json.loads(ln)
        for name in ('old','fresh'):
            a=Original(doc,name).run();b=Ready(doc,name).run()
            if a!=b:diff.append([doc['start'],name])
            else:matches+=1
    print(json.dumps({'prior_policy_records_unchanged':matches,'different':diff}))
    assert len(diff)==0
if __name__=='__main__':main()
