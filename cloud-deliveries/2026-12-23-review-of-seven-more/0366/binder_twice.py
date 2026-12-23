"""Two different binders with one written name in one admitted record (E3, a3b-pair).
f: rule 0 matches a.0 with variable b0 and reads f.r0.b0 (the VARIABLE);
   rule 1 analyses at the site r0 and reads f.r0.b0 (the BRANCH BINDER). The scopes are disjoint, so each read is unique."""
from names import *
import sys
def base(defs,start,sel,pool=None,decl=(('a',2),)):
    P={'e':['tuple',[]],'none':['case','option',2,0,'e'],'v':7,'w':9,'a0v':['case','a',2,0,'v'],'a1w':['case','a',2,1,'w']}; P.update(pool or {})
    return {'batch':'R0366','start':start,'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},
     'pool':P,'admissions':{'h':'a0v'},'offered':['h'],'builtin_pool':['e','none'],'grant':{'W':500,'C':500},'declarations':[list(x) for x in decl],'program':{'entry':'d','definitions':defs},'selection':sel}
two=lambda s:base({'d':{'parameters':['p'],'root':'t','sites':{'t':['tuple',['c1','c2']],'c1':['call','f',['x1']],'x1':['local','d.p'],'c2':['call','f',['x2']],'x2':['literal','a1w']}},
 'f':{'parameters':['q'],'rules':[{'patterns':[['con','a',0,[['var','b0']]]],'body':'u'},{'patterns':[['var','z']],'body':s}],
  'sites':{'u':['local','f.r0.b0'],s:['case_of','sub','a',[[1,'k']],'l'],'sub':['local','f.r1.z'],'k':['local','f.'+s+'.b0'],'l':['literal','v']}}},'two-binders-'+s,['d','c1',1])
# both in one scope, the shared text read by nobody
unread=base({'d':{'parameters':['p'],'root':'c1','sites':{'c1':['call','f',['x1']],'x1':['local','d.p']}},
 'f':{'parameters':['q'],'rules':[{'patterns':[['var','b0']],'body':'r0'}],'sites':{'r0':['case_of','sub','a',[[0,'k']],'l'],'sub':['literal','a1w'],'k':['literal','v'],'l':['literal','w']}}},'unread',['d','c1',1])
unread['program']['definitions']['f']['sites']['sub']=['literal','a0v']
if __name__=='__main__':
  for d in(two('r0'),two('s0'),unread):
    for o in OBS:
        c,so,se=run_raw(enc(d),o); print('==',d['start'],o,kind(c,so,se),se.decode()[:300])
        if o=='ordinary' and not c:
            for r in rows(so):
                def walk(x,p):
                    if isinstance(x,dict):
                        if 'binder' in x: print(r.get('transition',r.get('event')),r.get('site'),p,{k:v for k,v in x.items() if k in('binder','kind','origin','bound_at_prefix','bound_by_commit','source','reference')} if len(dump(x))<9000 else x['binder'])
                        for k,v in x.items(): walk(v,p+'/'+k)
                    elif isinstance(x,list):
                        for i,v in enumerate(x): walk(v,p+'/'+str(i))
                walk({k:v for k,v in r.items() if k!='start_context'},'')
