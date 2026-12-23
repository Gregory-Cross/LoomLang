"""python3 -B own.py REF SHARED OUTDIR : the review's own documents. The expected values stand in this file by hand (from EXPECTED.md); the evaluator is only compared with them."""
import sys,json,copy,os,hashlib,collections
REF,SH,OUT=sys.argv[1:4]; sys.path.insert(0,SH); sys.dont_write_bytecode=True
import ref; from norm import *
POOL={'n':1,'three':3,'seven':7,'empty':['tuple',[]],'none':['case','option',2,0,'empty'],'a':['case','c',2,0,'n'],'b':['case','c',2,1,'n'],'aa':['case','c',2,0,'a']}
L=lambda b:['local',b]; T=lambda x:['literal',x]; CALL=lambda f,*a:['call',f,list(a)]; V=lambda x:['var',x]; P0=lambda x:['con','c',0,[V(x)]]
def main(sites,root='use'): return {'parameters':['a'],'sites':{'rd':L('main.a'),**sites},'root':root}
def rules(ps,sites,*rs): return {'parameters':ps,'sites':sites,'rules':[{'patterns':p,'body':b} for p,b in rs]}
ID=rules(['p'],{'fx':L('f.r0.x')},([V('x')],'fx'))
def doc(name,defs,inp,target,after,W=128,C=32,sel=None):
    return {'batch':'review0292','start':name,'context':{'admission':'A0','admission_map':'M0','build':'H0','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P0','schedule':'no-external-interruption' if after is None else {'selection':target,'after':after,'cause':'s'},'scope':'serial-root'},'pool':POOL,'admissions':{'h':inp},'offered':['h'],'grant':{'W':W,'C':C},'declarations':[['c',2]],'program':{'entry':'main','definitions':defs},'selection':sel or ['main','entry',1],'builtin_pool':['empty','none']}
PROG={
 'Arm':({'main':main({'use':['case_of','rd','c',[[0,'arm'],[1,'br1']],None],'arm':L('main.use.b0'),'br1':T('seven')})},'a',['main','arm',1]),
 'ArmIn':({'main':main({'use':['case_of','in','c',[[0,'o0'],[1,'o1']],None],'in':['case_of','rd','c',[[0,'arm'],[1,'i1']],None],'arm':CALL('f','ar'),'ar':L('main.in.b0'),'i1':T('seven'),'o0':L('main.use.b0'),'o1':T('three')}),'f':ID},'aa',['main','arm',1]),
 'Two':({'main':main({'use':['case_of','in','c',[[0,'o0'],[1,'o1']],None],'in':['case_of','sub','c',[[0,'i0'],[1,'i1']],None],'sub':CALL('f','rd'),'i0':L('main.in.b0'),'i1':T('seven'),'o0':L('main.use.b0'),'o1':T('three')}),'f':ID},'aa',['main','sub',1]),
 'Body':({'main':main({'use':CALL('f','rd','l'),'l':T('seven')}),'f':rules(['p','q'],{'t':['tuple',['fx','fy']],'fx':L('f.r0.x'),'fy':L('f.r0.y')},([P0('x'),V('y')],'t'))},'a',['f','fy',1]),
 'Fail':({'main':main({'use':CALL('f','rd')}),'f':rules(['p'],{'fx':L('f.r0.x')},([P0('x')],'fx'))},'b',['main','use',1]),
 'FailJump':({'main':main({'use':CALL('f','rd')}),'f':rules(['p'],{'again':CALL('f','fx'),'fx':L('f.r0.x')},([P0('x')],'again'))},'a',['f','again',1]),
 'ArgSub':({'main':main({'use':['case_of','sub','c',[[0,'o0'],[1,'o1']],None],'sub':CALL('f','mk'),'mk':['case','c',0,'rd'],'o0':L('main.use.b0'),'o1':T('seven')}),'f':ID},'a',['main','mk',1]),
 'Jump':({'main':main({'use':['case_of','sub','c',[[0,'o0']],'els'],'sub':CALL('f','rd'),'o0':L('main.use.b0'),'els':T('seven')}),'f':rules(['p'],{'w':['case_of','fx','c',[[0,'again']],'fe'],'fx':L('f.r0.x'),'again':CALL('f','ar'),'ar':L('f.w.b0'),'fe':L('f.r0.x')},([V('x')],'w'))},'aa',['f','again',2]),
 # not in EXPECTED.md: added when the author's panel turned out to hold no rejected head before a stop
 'Reject':({'main':main({'use':CALL('f','l','rd'),'l':T('seven')}),'f':rules(['p','q'],{'f0':L('f.r0.y'),'t':['tuple',['fu','fv']],'fu':L('f.r1.u'),'fv':L('f.r1.v')},([V('x'),P0('y')],'f0'),([V('u'),V('v')],'t'))},'b',['f','fv',1]),
 # not in EXPECTED.md: found by reading the author's models. A priced visit is counted at the event (CALL.md:3, :13), so the inner tuple is visit 1
 'Nest':({'main':main({'use':CALL('f','rd')}),'f':rules(['p'],{'t':['tuple',['r']],'r':CALL('f','fx'),'fx':L('f.r0.x'),'e':L('f.r1.y')},([P0('x')],'t'),([V('y')],'e'))},'aa',['f','t',1]),
}
# Two hand values were corrected after the first run, both slips of mine against the page: Reject0 costs 6+7=13, not 11 (EDITION.md:47);
# a sum short of work alone has the exact construction deficit 0, not null, since every possible width fits (EDITION.md:53).
# name: (paid, W, C at Q and H; held pair; paid, W, C at K; matcher lines; cuts; unscheduled paid, W, C, ending, result; unscheduled matcher lines)
HAND={
 'Arm':(2,2,0,[1,0],3,3,0,[],[],3,3,0,'return',1,[]),
 'ArmIn':(3,3,0,[1,0],4,4,0,[],[['main','use',1]],6,6,0,'return',1,['matched']),
 'Two':(2,2,0,[1,0],3,3,0,[],[['main','in',1],['main','use',1]],6,6,0,'return',1,['matched']),
 'Body':(5,5,0,[1,0],6,6,0,['matched'],[],7,13,3,'return','⟨1,7⟩',['matched']),
 'Fail':(2,2,0,[1,0],3,3,0,[],[],3,3,0,'failure',{'held':[],'payload':{'arguments':['c.1(1)'],'definition':'f'}},['unmatched']),
 'FailJump':(4,4,0,[1,0],5,5,0,['matched'],[],5,5,0,'failure',{'held':[],'payload':{'arguments':[1],'definition':'f'}},['matched','unmatched']),
 'ArgSub':(2,2,0,[3,2],3,5,2,[],[['main','use',1]],6,8,2,'return','c.0(1)',['matched']),
 'Jump':(8,8,0,[1,0],9,9,0,['matched','matched'],[['main','use',1]],10,10,0,'return','option.0(⟨⟩)',['matched']*3),
 'Nest':(8,8,0,[3,2],9,11,2,['matched']*3,[],10,14,4,'return','⟨⟨1⟩⟩',['matched']*3),
 'Reject':(5,5,0,[1,0],6,6,0,['matched'],[],7,13,3,'return','⟨7,c.1(1)⟩',['matched']),
}
SHORT={'Q':'before-quote','H':'hold','K':'commit'}
bad=[]; files=collections.OrderedDict(); cnt=collections.Counter()
def run(d):
    R={}
    for o in('ordinary','linked-exact'):
        e,b,err=ref.run(REF,d,o)
        if e: return e,err,None
        R[o]=ref.records(b); page(d,R[o],o)
    must(strip(R['ordinary'])==strip(R['linked-exact']),'observers')
    return 0,'',R
def check(d,want):
    name=d['start']
    try: e,err,R=run(d)
    except Bad as x: bad.append((name,'page: '+str(x))); print('FAIL',name,x); return None
    if want is None:
        files[name]=(d,{'exit':e,'error':err.strip()[:160]}); ok=e==2 and not R; cnt['document error']+=1
        print('%-14s exit %d %s %s'%(name,e,err.strip()[:110],'' if ok else '<<< want exit 2')); 
        if not ok: bad.append((name,e))
        return None
    if e: bad.append((name,err)); print('FAIL',name,err); return None
    s=summary(d,R['linked-exact']); files[name]=(d,{'exit':0,**s})
    got={k:s.get(k) for k in want}; ok=got==want
    cnt[s['ending'],s.get('after') or '',]+=1
    print('%-14s %-12s %-12s paid %2d spent %-9s available %-9s out %-7s match %s cuts %s %s'%(name,s['ending'],s.get('after',''),s['paid'],s['spent'],s['available'],s.get('outstanding',''),s['match'],[c[1] for c in s['cuts']],s.get('result') if s['ending']=='return' else s.get('failure') or s.get('deficits') or ''))
    if not ok: bad.append((name,want,got)); print('   WANT',want)
    return R
print('== stops at the places the author names as missing')
RR={}
for n,(defs,inp,t) in PROG.items():
    p,w,c,q,p2,w2,c2,m,cu,p3,w3,c3,end,res,m3=HAND[n]
    for k,a in SHORT.items():
        x=(p2,w2,c2) if k=='K' else (p,w,c)
        RR[n+k]=check(doc(n+k,defs,inp,t,a),{'ending':'interrupt','after':a,'cause':'s','place':t,'paid':x[0],'spent':[x[1],x[2]],'available':[128-x[1],32-x[2]],'outstanding':q if k=='H' else [0,0],'released':[q] if k=='H' else [],'match':m,'cuts':cu,'linked':[[1,0],[127,32]]})
    RR[n+'0']=check(doc(n+'0',defs,inp,t,None),{'ending':end,'paid':p3,'spent':[w3,c3],'match':m3,'cuts':[],**({'result':res} if end=='return' else {'failure':res})})
print('== finer points')
def fine(label,x,y):
    ok=x==y; print('%-78s %s'%(label,'yes' if ok else 'NO: %r'%(x,)))
    if not ok: bad.append((label,x,y))
last=lambda R:[r for r in R['linked-exact'] if r['kind']=='private-event'][-1]
r=last(RR['BodyQ'])['pending_construction']; fine('BodyQ: tuple frame open, x done, its contribution read, waiting for y',[(f['child'],f['position'],[c['reference'] for c in f['completed']],[c['contribution'] for c in f['contribution_reads']]) for f in r],[('fy',2,['n'],[1])])
r=last(RR['ArgSubH']); fine('ArgSubH: frame of the call f open with nothing obtained',[(f['occurrence'],f['position'],f['completed']) for f in r['pending_arguments']],[('sub',1,[])])
fine('ArgSubK: formation published, no owner reached f',(last(RR['ArgSubK'])['terminal']['commit']['commit_ordinal'],len(last(RR['ArgSubK'])['pending_arguments'])),(3,1))
fine('JumpH: activations of the two turns in the lines',[r2['callee_activation'] for r2 in RR['JumpH']['linked-exact'] if r2.get('transition')=='rule-selection'],[2,3])
fine('JumpK: no frame of the replaced activation left',(last(RR['JumpK'])['activation'],last(RR['JumpK'])['pending_arguments']),(3,[]))
j=[r2 for r2 in RR['RejectQ']['linked-exact'] if r2.get('transition')=='rule-selection'][0]; fine('RejectQ: head 0 rejected at parameter 2 with x bound and discarded, head 1 chosen',(j['rejected'][0]['failing_position'],[b['binder'] for b in j['rejected'][0]['discarded_bindings']],j['selected']['rule']),(2,['f.r0.x'],1))
fine('NestH: the stop is at the inner tuple, activation 3, and the outer tuple is still open',(last(RR['NestH'])['activation'],[f['activation'] for f in last(RR['NestH'])['pending_construction']]),(3,[2]))
for n in('Fail','FailJump'):
    a,b=RR[n+'K']['linked-exact'],RR[n+'0']['linked-exact']; x,y=last(RR[n+'K']),last(RR[n+'0'])
    strip2=lambda z:{k:v for k,v in z.items() if k not in('start','start_context','terminal')}
    fine(n+'K: same paid event as before the failure, but for terminal.stop',strip2(x)==strip2(y) and {k:v for k,v in x['terminal'].items() if k!='stop'}==y['terminal'],True)
print('== allowance and stop at the same event')
F=lambda sites,body:{'main':main({'use':CALL('f','rd')}),'f':rules(['p'],{'fx':L('f.r0.x'),**sites},([V('x')],body))}
add={'z':['prim','add',['fx','l']],'l':T('seven')}; cmp_={'z':['prim','compare',['fx','l']],'l':T('seven')}; mk={'z':['case','c',0,'fx']}
sub={'z':['prim','sub',['l','fx']],'l':T('seven')}; get={'z':['get','tt','l'],'tt':['tuple',['fx']],'l':T('n')}
ret=rules(['p'],{'fx':L('f.r0.x')},([V('x')],'fx'))
# name: definitions, target, paid before, spent before, work, construction. Hand prices: EDITION.md:23, :27, :31-32, :44, :33-35
G={'Call':({'main':main({'use':CALL('f','rd')}),'f':ret},['main','use',1],2,(2,0),(1,0)),
   'Case':(F(mk,'z'),['f','z',1],4,(4,0),(4,2)),
   'Add':(F(add,'z'),['f','z',1],5,(5,0),(2+3+4+16+8,4)),
   'Sub':(F(sub,'z'),['f','z',1],5,(5,0),(3+2+3+16+8,3)),
   'Cmp':(F(cmp_,'z'),['f','z',1],5,(5,0),(2+3+3+16+1,2)),
   'Get':(F(get,'z'),['f','z',1],6,(5+4,2),(1+1+1,0)),
   'Entry':({'main':main({},'rd')},['main','entry',1],0,(0,0),(1,0))}
for n,(defs,t,p,sp,q) in G.items():
    grid=[('F',0,0),('W',1,0)]+([('C',0,1),('B',1,1)] if q[1] else [])
    for g,dw,dc in grid:
        W,C=sp[0]+q[0]-dw,sp[1]+q[1]-dc
        for k,a in SHORT.items():
            nm='%s%s%s'%(n,g,k); mline=(['matched'] if t[0]=='f' else [])
            base={'place':t,'paid':p,'spent':list(sp),'available':[W-sp[0],C-sp[1]]}
            if g=='F' or k=='Q':
                if g=='F' and k=='K': base.update(paid=p+1,spent=[W,C],available=[0,0])
                want={**base,'ending':'interrupt','after':a,'outstanding':list(q) if k=='H' else [0,0],'released':[list(q)] if k=='H' else [],'match':mline}
            else:
                ax='work' if dw else 'construction'
                want={**base,'ending':ax,'deficits':[dw,None if n in('Add','Sub') and dw and dc else dc],'match':['unreached'] if n=='Call' else mline}
            RR[nm]=check(doc(nm,defs,'three',t,a,W,C),want)
phases=lambda n:[f['phase'] for f in last(RR[n])['fragments']]
print('phases of the last event:'); [print('  %-8s %s'%(n,' '.join(phases(n)) or '(none)')) for n in('AddFQ','AddFH','AddFK','AddWH','AddCH','AddCQ','AddBH','CaseCH','CaseWH','CaseBH')]
fine('AddFH: work hold, sizing, full hold, stop, one release of the full pair',(phases('AddFH')[-3:],last(RR['AddFH'])['holds_released'],last(RR['AddFH'])['holds_reached']),(['FullHold','HostStop','Release'],[[33,4]],[[33,0],[33,4]]))
fine('AddCH: only the work hold is taken and released, no debit',(last(RR['AddCH'])['holds_reached'],last(RR['AddCH'])['holds_released'],last(RR['AddCH'])['event_debit']),([[33,0]],[[33,0]],[0,0]))
fine('AddBH: short of both, width 3 or 4 against 3, nothing sized',[(w['classification'],w['possible_widths']['members'],w['minimum'],w['exact_deficit']) for w in [[f for f in last(RR['AddBH'])['fragments'] if f['phase']=='WorkCheck'][0]['width_evidence']]],[('undetermined',[3,4],0,None)])
for k,a in SHORT.items():
    RR['Op2'+k]=check(doc('Op2'+k,F(add,'z'),'three',['f','l',1],a),{'ending':'interrupt','paid':5 if k=='K' else 4,'place':['f','l',1],'match':['matched']})
r=last(RR['Op2Q']); fine('Op2Q: stop in operand two keeps operand one, without an amount (EDITION.md:49, A12)',[(f.get('occurrence'),f.get('position'),[c.get('reference') for c in f['completed']],'contribution_reads' in f) for f in r.get('pending_construction',[])+r.get('pending_primitives',[])],[('z',2,['three'],False)])
print('== legal but never reached; more visits; other selections')
defs,inp,t=PROG['Jump']; check(doc('JumpFar',defs,inp,['f','again',3],'hold'),{'ending':'return','paid':10,'spent':[10,0],'result':'option.0(⟨⟩)'})
check(doc('Sel',PROG['Fail'][0],'b',['main','use',1],'commit',sel=['main','use',1]),{'ending':'interrupt','linked':[[1,0],[125,32]]})
check(doc('SelHeld',PROG['Fail'][0],'b',['main','use',1],'hold',sel=['main','use',1]),{'ending':'interrupt','linked':[[0,0],[126,32]]})
print('== document errors')
def err(n,f):
    d=doc(n,PROG['ArgSub'][0],'a',['main','mk',1],'hold'); f(d['context']); d=json.loads(json.dumps(d)); check(d,None)
S_=lambda k,v:lambda c:c['schedule'].__setitem__(k,v)
err('ErrCaseOf',S_('selection',['main','use',1])); err('ErrEntryF',S_('selection',['f','entry',1])); err('ErrVisit0',S_('selection',['main','mk',0])); err('ErrUnknown',S_('selection',['main','zz',1])); err('ErrQuote',S_('after','quote')); err('ErrExtra',S_('scheduled_stage','after_full_hold')); err('ErrCause',S_('cause',3)); err('ErrRule',S_('after','rule-selection'))
print('counts',{str(k):v for k,v in sorted(cnt.items(),key=str)}); print('differences from the hand values:',len(bad)); [print('  ',b) for b in bad]
os.makedirs(OUT,exist_ok=True)
with open(OUT+'/OWN-DOCS.jsonl','w') as f:
    for n,(d,s) in files.items(): f.write(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
with open(OUT+'/OWN-ANSWERS.json','w') as f: json.dump({n:s for n,(d,s) in files.items()},f,ensure_ascii=False,indent=0)
print('== plants: a wrong hand value or a changed stream must be seen')
def seen(label,d,f):
    e,_,R=run(d); f(R['linked-exact'])
    try: page(d,R['linked-exact'],'linked-exact'); print('  MISSED',label); return False
    except Bad as x: print('  SEEN  ',label,'->',x); return True
dd=lambda n:files[n][0]; iS=lambda rs,k:[i for i,r in enumerate(rs) if r.get('transition')==k]; q=[]
def swap(rs): i,j=iS(rs,'analysis-subject-cut'); rs[i],rs[j]=rs[j],rs[i]
q.append(seen('two cuts in the wrong order',dd('TwoH'),swap))
q.append(seen('a cut for the closed inner analysis',dd('ArmInH'),lambda rs:rs.insert(-1,{**rs[iS(rs,'analysis-subject-cut')[0]],'occurrence':'in'})))
q.append(seen('a cut after a failure',dd('Fail0'),lambda rs:rs.insert(-1,{**rs[-2],'transition':'analysis-subject-cut'})))
q.append(seen('a matcher line after a stop at the failing call',dd('FailK'),lambda rs:rs.insert(-1,{**run(dd('Fail0'))[2]['linked-exact'][-2],'start_context':rs[0]['start_context']})))
q.append(seen('work refusal reported as construction',dd('CaseBH'),lambda rs:[r for r in rs if r['kind']=='private-event'][-1]['terminal']['stop'].__setitem__('axis','construction')))
q.append(seen('the stop placed after the allowance check',dd('CaseWQ'),lambda rs:rs.__setitem__(slice(None),[*run(dd('CaseWH'))[2]['linked-exact']]) or [r.__setitem__('start_context',{**r['start_context'],'schedule':dd('CaseWQ')['context']['schedule']}) for r in rs[:-1]]))
q.append(seen('the hold stop reported though construction is short',dd('AddCH'),lambda rs:[r.update(terminal={'stop':{'after':'hold'}}) for r in rs if r.get('occurrence')=='z']))
_n=len(bad); check(dd('TwoK'),{'cuts':[['main','use',1],['main','in',1]]}); q.append(len(bad)>_n); print('  SEEN  ' if q[-1] else '  MISSED','a wrong hand value (order of the cuts of TwoK)')
print('plants seen %d of %d'%(sum(q),len(q)))
