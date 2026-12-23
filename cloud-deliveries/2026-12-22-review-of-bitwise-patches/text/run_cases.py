# Minimal starts, run in both programs (e4.mjs by node, cases/evaluate.py by python). usage: run_cases.py TEXT
import json,subprocess,sys
T=sys.argv[1]; OUT=[]
def go(name,root,sites,inp='v5',W=5000,C=500,defs=None,sched='no-external-interruption',sel=None,pool=None,bp=('e','none'),obs='linked-exact'):
    P={'e':['tuple',[]],'none':['case','option',2,0,'e'],'v0':0,'v1':1,'v2':2,'v3':3,'v5':5,'v7':7,'box':['case','a',2,1,'v7']} if pool is None else pool
    D={'d':{'parameters':['p'],'root':root,'sites':sites}}; D.update(defs or {})
    s={'batch':'T','start':name,'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K','hash':'H','profile':'a4-pair'},'export':'b','program':'P','schedule':sched,'scope':'serial-root'},
       'pool':P,'builtin_pool':list(bp),'admissions':{'h':inp},'offered':['h'],'grant':{'W':W,'C':C},'declarations':[['a',2]],'program':{'entry':'d','definitions':D},'selection':sel or ['d',root,1]}
    t=json.dumps(s,ensure_ascii=False,separators=(',',':'))
    a=subprocess.run(["node",T+'/second-evaluator/e4.mjs',obs],input=t.encode(),capture_output=True)
    open('start.json','w').write(t)
    b=subprocess.run([sys.executable,'-B',T+'/cases/evaluate.py','start.json',obs],capture_output=True)
    same=a.stdout==b.stdout and (a.returncode==0)==(b.returncode==0)
    L=[json.loads(x) for x in a.stdout.decode().splitlines()]
    OUT.append((same,len(L)))
    print('\n##',name,'| both programs equal:',same,'| lines',len(L),'exit',a.returncode,(a.stderr+b.stderr).decode()[:200] if not same else '')
    return L
J=lambda x:json.dumps(x,ensure_ascii=False)
kinds=lambda L:[x.get('transition') or (x['site']+':'+x['phase'] if x['kind']=='private-event' else x['kind']) for x in L]
ev=lambda L,site,v=1:[x for x in L if x.get('site')==site and x['kind']=='private-event'][v-1]
fr=lambda e,p:next((f for f in e['fragments'] if f['phase']==p),None)
def binop(name,op,x,y,**k): return go(name,'n',{'n':['prim',op,['x','y']],'x':['literal',x],'y':['literal',y]},**k)
rng=lambda z:[(r['position'],r['first'],r['last'],r['sweep']) for r in z]
def shl(op,x,y): return binop(f'{op}-{x}-{y}',op,x,y)
F=lambda body,p='q':{'f':{'parameters':[p],**body}}
rules=lambda pats,body,sites:F({'rules':[{'patterns':[p],'body':body} for p in pats],'sites':sites})
# T1
for nm,pat,inp in (('T1-depth0',['con','a',1,[]],'box'),('T1-tag',['con','a',0,[]],'box'),('T1-noncase',['con','a',0,[]],'v5')):
    L=go(nm,'c',{'c':['call','f',['x']],'x':['local','d.p']},inp=inp,defs=rules([pat],'z',{'z':['literal','v5']}))
    r=[x for x in L if x.get('transition')=='rule-selection'][0]['rejected'][0]; print(J(r['failure']),'last access depth',r['accesses'][-1]['payload_depth'],r['accesses'][-1]['access'])
# T2/T3: chosen else-body bare, passed as call argument
L=go('T2-T3','c',{'c':['call','f',['o']],'o':['case_of','s','a',[],'i'],'s':['literal','v5'],'i':['literal','v5']},defs=F({'root':'z','sites':{'z':['literal','v5']}}))
q=ev(L,'d.c')['fragments'][0]['prepayment'][0]; print('one bare',q['origin']['site'],q['paid_event']['site'])
L=go('T2-chosen','c',{'c':['call','f',['o']],'o':['case_of','s','a',[[1,'i']],'y'],'s':['local','d.p'],'i':['case_of','t','a',[],'u'],'t':['literal','v5'],'u':['literal','v5'],'y':['literal','v5']},inp='box',defs=F({'root':'z','sites':{'z':['literal','v5']}}))
q=ev(L,'d.c')['fragments'][0]['prepayment'][0]; print('chosen body bare: origin',q['origin']['site'],'paid',q['paid_event']['site'])
L=go('T3-chain','c',{'c':['call','f',['o']],'o':['case_of','i','a',[],'y'],'i':['case_of','t','a',[],'u'],'t':['literal','v5'],'u':['literal','v5'],'y':['literal','v5']},defs=F({'root':'z','sites':{'z':['literal','v5']}}))
q=ev(L,'d.c')['fragments'][0]['prepayment'][0]; print('subject bare: origin',q['origin']['site'],'paid',q['paid_event']['site'])
# T4-T6 
R=rules([['var','x']],'z',{'z':['literal','v5']}); C2={'o':['case_of','c','a',[],'y'],'y':['literal','v5'],'c':['call','f',['x']],'x':['local','d.p']}
for a in ('before-quote','hold','commit'): print(kinds(go('T4-'+a,'o',C2,defs=R,sel=['d','c',1],sched={'selection':['d','c',1],'after':a,'cause':'k'})))
L=go('T5-refused','o',C2,defs=R,W=2,sel=['d','c',1]); print(kinds(L),J(L[-1]['projection']['stop']))
print(kinds(go('T6-unmatched','o',C2,defs=rules([['con','a',0,[]]],'z',{'z':['literal','v5']}),sel=['d','c',1])))
# T7
SH={'n':['prim','mul',['k','k']]}
for nm,ks in (('literal',{'k':['literal','v3']}),('sum',{'k':['prim','add',['u','u']],'u':['literal','v1']}),('get',{'k':['get','t','i'],'t':['tuple',['w']],'w':['literal','v5'],'i':['literal','v0']}),('wrong',{'k':['prim','add',['u','w']],'u':['literal','e'],'w':['literal','v1']}),('divmod',{'k':['prim','divmod',['u','w']],'u':['literal','v1'],'w':['literal','v3']}),('call-read',{'k':['call','f',['u']],'u':['literal','v3']}),('let-sum',{'k':['let','a','b'],'a':['literal','v3'],'b':['prim','add',['g','g']],'g':['local','d.k']})):
    L=go('T7-shared-'+nm,'n',{**SH,**ks},defs=F({'root':'z','sites':{'z':['local','f.q']}}) if nm=='call-read' else None)
    print([o['reference'] for o in ev(L,'d.n')['source']['operands']],'visits of k',[x['visit'] for x in L if x.get('site')=='d.k'and x['kind']=='private-event'])
L=go('T7-shared-twice','m',{'m':['let','c1','c2'],'c1':['call','f',['x']],'x':['local','d.p'],'c2':['call','f',['y']],'y':['local','d.p']},defs=F({'root':'w','sites':{'w':['prim','mul',['k','k']],'k':['local','f.q']}}),sel=['d','entry',1]); print('visits of f.k',[x['visit'] for x in L if x.get('site')=='f.k'])
L=go('T1-nested','c',{'c':['call','f',['x']],'x':['case','a',0,'y'],'y':['local','d.p']},inp='box',defs=rules([['con','a',0,[['con','a',0,[]]]]],'z',{'z':['literal','v5']})); r=[x for x in L if x.get('transition')=='rule-selection'][0]['rejected'][0]; print(J(r['failure']),'pattern at depth 1, last access',r['accesses'][-1]['payload_depth'])
# T9 against TUPLE.md:21
L=go('T9-equal-tuples','t',{'t':['tuple',['a','b']],'a':['tuple',['x']],'b':['tuple',['x2']],'x':['literal','v5'],'x2':['literal','v5']}); print('slots',fr(ev(L,'d.t'),'Stage')['slots'])
L=go('T9-equal-to-pool','t',{'t':['tuple',[]]}); print('empty tuple formed, e in pool:',fr(ev(L,'d.t'),'Stage')['reference'])
L=binop('T9-small-certified','shl','v2','v7',W=4,C=0); w=fr(ev(L,'d.n'),'WorkCheck')['width_evidence']; print('W left 1:',J(w['possible_widths']),w['minimum'],ev(L,'d.n')['requested'])
# T10
for x,y in (('v0','v0'),('v0','v5'),('v5','v0'),('v1','v2'),('v1','v1')):
    e=ev(binop(f'T10-{x}-{y}','mul',x,y),'d.n'); print('size',rng(fr(e,'SizePass')['digit_ranges']),'emission',rng(fr(e,'Stage')['digit_ranges']))
# digits, all small pairs
for op,x,y in [(o,x,y) for o in ('and','or','xor') for x,y in (('v0','v0'),('v1','v1'),('v5','v1'),('v0','v5'),('v5','v2'))]+[('shr','v0','v0'),('shr','v5','v7'),('shr','v1','v2'),('shl','v0','v5'),('divmod','v0','v1'),('divmod','v1','v5'),('divmod','v5','v7'),('compare','v5','v5'),('compare','v5','v1')]:
    e=ev(binop(f'{op}-{x}-{y}',op,x,y),'d.n'); s=fr(e,'SizePass'); g=fr(e,'Stage'); print('size',s and rng(s['digit_ranges']),'emission',rng((g.get('order_witness') or g)['digit_ranges']))
# stop at commit of the whole subject; stop at commit of an initializer; hold in get
print(kinds(go('stop-commit-subject','o',{'o':['case_of','x','a',[],'y'],'x':['local','d.p'],'y':['literal','v5']},sel=['d','x',1],sched={'selection':['d','x',1],'after':'commit','cause':'k'})))
print(kinds(go('stop-commit-initializer','l',{'l':['let','x','y'],'x':['local','d.p'],'y':['local','d.l']},sel=['d','x',1],sched={'selection':['d','x',1],'after':'commit','cause':'k'})))
L=go('stop-before-quote','n',{'n':['prim','mul',['x','x']],'x':['local','d.p']},sched={'selection':['d','n',1],'after':'before-quote','cause':'k'}); e=ev(L,'d.n'); print('phase',e['phase'],'fragments',e['fragments'],'primitive' in e,J(e['terminal']))
L=go('stop-hold-get','n',{'n':['get','t','i'],'t':['tuple',['x']],'x':['literal','v5'],'i':['literal','v0']},sched={'selection':['d','n',1],'after':'hold','cause':'k'}); print([f['phase'] for f in ev(L,'d.n')['fragments']])
# names: e and none in the pool, but not used / used only in dead code
PL={'e':['tuple',[]],'none':['case','option',2,0,'e'],'v5':5,'zz':0}
def nm(name,defs=None,bp=(),root='n',s=None): 
    L=go(name,root,s or {'n':['prim','compare',['x','x']],'x':['local','d.p']},pool=PL,bp=bp,defs=defs); print('payload',(fr(ev(L,'d.n'),'Stage')or{}).get('slots'),'canonical_zero' in L[0]['start_context'])
nm('names-unused'); nm('names-dead-literal',F({'root':'z','sites':{'z':['literal','none']}})); nm('names-builtin',bp=('none',))
L=go('zero-divide-canonical','n',{'n':['prim','divmod',['x','z']],'x':['local','d.p'],'z':['prim','sub',['x1','x1']],'x1':['local','d.p']},pool={'v5':5},bp=()); print(fr(ev(L,'d.n'),'Stage')['slots'],ev(L,'d.n')['source']['operands'][1]['reference'])
# certified stops, C 0,1, huge ; W=0
for x,y,W,C in (('v0','v5',3,0),('v1','v5',3,1),('v1','v5',3,40),('v5','v5',3,6),('v5','v5',3,500),('v1','v2',3,0),('v1','v2',3,2),('v5','v2',3,0)):
    e=ev(binop(f'W0-shl-{x}-{y}-C{C}','shl',x,y,W=W,C=C),'d.n'); w=fr(e,'WorkCheck'); v=w['width_evidence']; print('certified','work_certificate' in w,J(v['possible_widths']),J(v['deficit_image']),'min',J(v['minimum']),v['classification'],v['exact_deficit'],e['requested'],e['deficits'])
print('\nTOTAL',len(OUT),'starts, equal',sum(s for s,_ in OUT),'different',sum(not s for s,_ in OUT))
