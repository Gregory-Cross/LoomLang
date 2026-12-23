# The full list of endings, refusals, stops and document errors, made from EDITION.md (E3), its descriptor's
# contract and PROGRAM-INPUT.md (PI) alone, each with a smallest document of its own.
# reasons.py OUTDIR : writes reasons.jsonl and OUTDIR/<id>.json
import copy,json,os,sys
R=[]
def raw(o): return json.dumps(o,ensure_ascii=False,separators=(',',':')).encode()+b'\n'
def add(i,group,why,src,doc,expect,obs='both'):
    if isinstance(doc,dict): doc=raw(doc)
    R.append(dict(id=i,group=group,why=why,source=src,expect=expect,observer=obs)); DOC[i]=doc
DOC={}
def base(sites=None,defs=None,pool=None,W=1000,C=1000,x='v2',decl=None,prof='a3b-pair',sel=None,sched='no-external-interruption',bp=None,params=('p',),root='n0'):
    d={'parameters':list(params),'root':root,'sites':sites or {'n0':['local','d.p']}}
    D={'d':d}; D.update(defs or {})
    P={'v0':0,'v1':1,'v2':2,'v3':3}; P.update(pool or {})
    return {'admissions':{'h0':x},'batch':'B','builtin_pool':bp if bp is not None else [],
      'context':{'admission':'A0','admission_map':'M','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':prof},
        'export':'b','program':'P','schedule':sched,'scope':'serial-root'},
      'declarations':[['a',2]] if decl is None else decl,'grant':{'C':C,'W':W},'offered':['h0'],'pool':P,
      'program':{'definitions':D,'entry':'d'},'selection':sel or ['d','entry',1],'start':'S'}
def ruled(rules,sites,params=('q',)): return {'parameters':list(params),'rules':rules,'sites':sites}
AX=['con','a',0,[['var','x']]]
def rich(**k):
    s={'n0':['let','n1','n2'],'n1':['call','f',['n3']],'n2':['local','d.n0'],'n3':['case','a',0,'n4'],'n4':['local','d.p']}
    f=ruled([{'patterns':[AX],'body':'b0'},{'patterns':[['var','y']],'body':'b1'}],{'b0':['local','f.r0.x'],'b1':['local','f.r1.y']})
    return base(s,{'f':f},**k)
# ---------- (a) endings
PRE={'e':['tuple',[]],'t':['tuple',['v1','v2']],'c':['case','a',2,0,'v1']}
def lit(l): return ['literal',l]
def bin_(op,l,r): return {'n0':['prim',op,['n1','n2']],'n1':lit(l),'n2':lit(r)}
PL={'parameters':['q'],'root':'b','sites':{'b':['local','g.q']}}
RL=ruled([{'patterns':[['var','x']],'body':'b'}],{'b':['local','f.r0.x']})
# row -> (sites, defs, paid before, price)   widths: v1:1 v2:2 v3:2
def p(a,b): return (2*(a+b+2)).bit_length()
def addw(a,b): m=max(a,b); return a+b+(m+1)+4*p(a,b)+2*(m+1)
def subw(a,b): m=max(a,b); return a+b+a+4*p(a,b)+2*(m+1)
ROW={
 'top.entry':({'n0':lit('v1')},{},0,(1,0),'entry'),
 'literal.read':({'n0':lit('v1')},{},1,(1,0),'n0'),
 'local.read':({'n0':['local','d.p']},{},1,(1,0),'n0'),
 'call.ordinary.plain':({'n0':['call','g',['n1']],'n1':lit('v1')},{'g':PL},2,(1,0),'n0'),
 'call.ordinary.ruled':({'n0':['call','f',['n1']],'n1':lit('v1')},{'f':RL},2,(1,0),'n0'),
 'tuple.form':({'n0':['tuple',['n1']],'n1':lit('v1')},{},2,(3,2),'n0'),
 'case.form':({'n0':['case','a',0,'n1'],'n1':lit('v1')},{},2,(3,2),'n0'),
 'add.natural':(bin_('add','v2','v3'),{},3,(addw(2,2),3),'n0'),
 'add.wrong-kind':(bin_('add','t','v1'),{},3,(3,0),'n0'),
 'sub.natural':(bin_('sub','v3','v1'),{},3,(subw(2,1),2),'n0'),
 'sub.wrong-kind':(bin_('sub','v1','c'),{},3,(3,0),'n0'),
 'compare.different-width':(bin_('compare','v1','v2'),{},3,(1+2+3+4*p(1,2)+1,2),'n0'),
 'compare.same-width':(bin_('compare','v2','v3'),{},3,(2+2+3+4*p(2,2)+1+4,2),'n0'),
 'compare.wrong-kind':(bin_('compare','t','c'),{},3,(3,0),'n0'),
 'get.inside':({'n0':['get','n1','n2'],'n1':lit('t'),'n2':lit('v1')},{},3,(3,0),'n0'),
 'get.outside':({'n0':['get','n1','n2'],'n1':lit('t'),'n2':lit('v2')},{},3,(4,0),'n0'),
 'get.wrong-kind':({'n0':['get','n1','n2'],'n1':lit('c'),'n2':lit('v2')},{},3,(4,0),'n0'),
 'length.tuple':({'n0':['length','n1'],'n1':lit('t')},{},2,(3,2),'n0'),
 'length.wrong-kind':({'n0':['length','n1'],'n1':lit('c')},{},2,(2,0),'n0')}
for w,x in (('natural','v2'),('tuple','t'),('case','c')):
    add('return.'+w,'ending','returns a '+w,'E3-e projection',base(x=x,pool=PRE),'return')
add('return.bare-none','ending','returns a none no event formed (analysis outside)','E3-c',base({'n0':['case_of','n1','a',[[0,'n2'],[1,'n3']],None],'n1':['local','d.p'],'n2':lit('v1'),'n3':lit('v1')}),'return')
for r,(s,df,before,(w,c),o) in ROW.items():
    K=dict(defs=df,pool=PRE,sel=['d',o,1])
    if w>0:
        cs=before+w-1
        add('cut.work.'+r,'ending','cut by work alone at '+r,'E3-b prices, S3 A09',base(s,W=cs,C=1000,**K),'cut work')
    if c>0:
        add('cut.construction.'+r,'ending','cut by construction alone at '+r,'E3-b prices',base(s,W=before+w,C=c-1,**K),'cut construction')
        add('cut.both.'+r,'ending','cut short of both at '+r,'E3-b prices',base(s,W=before+w-1,C=0,**K),'cut work')
    for ph in ('before-quote','hold','commit'):
        add('stop.%s.%s'%(ph,r),'stop','interrupted %s at %s'%(ph,r),'E3-e schedule',base(s,sched={'selection':['d',o,1],'after':ph,'cause':'power'},**K),'interruption')
cz={'selection':['d','n0',2],'after':'hold','cause':'power'}
add('stop.never.visit','stop','stop never reached: the visit does not occur','E3-e',base(sched=cz),'return')
add('stop.never.site-untaken','stop','stop never reached: the site lies in a branch not taken','E3-e',base({'n0':['case_of','n1','a',[[0,'n2']],'n3'],'n1':lit('c'),'n2':lit('v1'),'n3':lit('v2')},pool=PRE,sched={'selection':['d','n3',1],'after':'commit','cause':'power'}),'return')
add('stop.never.hold-of-refused','stop','stop at hold or commit of an event that is cut: the cut stands','E3-e',base(W=1,C=0,sched={'selection':['d','n0',1],'after':'hold','cause':'power'}),'cut work')
add('stop.before-quote.of-refused','stop','stop before the quote of an event the grant would refuse: the stop stands','E3-e',base(W=1,C=0,sched={'selection':['d','n0',1],'after':'before-quote','cause':'power'}),'interruption')
add('stop.open-subjects','stop','stop with two open analyses: two cut lines, inside out','E3-e B08',base({'n0':['case_of','n1','a',[],'n5'],'n1':['case_of','n2','a',[],'n4'],'n2':lit('c'),'n4':lit('v1'),'n5':lit('v2')},pool=PRE,sched={'selection':['d','n2',1],'after':'hold','cause':'power'}),'interruption')
def fail(sites,**k):
    g=ruled([{'patterns':[['con','a',1,[]]],'body':'b'}],{'b':lit('v1')})
    return base(sites,{'f':g},pool=PRE,**k)
call={'k0':['call','f',['k1']],'k1':lit('v1')}
add('failure.non-case','ending','no head matches: the argument is no case','E3-c B06',fail({**call},root='k0'),'failure')
add('failure.different-tag','ending','no head matches: other case number','E3-c B06',fail({'k0':['call','f',['k1']],'k1':lit('c')},root='k0'),'failure')
fd=fail({'k0':['call','f',['k1']],'k1':lit('c1')},root='k0'); fd['pool']['c1']=['case','a',2,1,'v1']
add('failure.non-empty-payload','ending','no head matches: pattern without child over a payload that is not the empty tuple','E3-d, B05',fd,'failure')
for n,s in {'add':['prim','add',['k0','z']],'sub':['prim','sub',['k0','z']],'compare':['prim','compare',['k0','z']],'get':['get','k0','z'],'length':['length','k0'],'tuple':['tuple',['k0','z']],'case':['case','a',0,'k0'],'let':['let','k0','z'],'subject':['case_of','k0','a',[],'z'],'argument':['call','g',['k0']]}.items():
    ss={'n0':s,**call}
    if 'z' in json.dumps(s): ss['z']=lit('v2')
    dd=fail(ss); 
    if n=='argument': dd['program']['definitions']['g']=PL
    add('failure.through.'+n,'ending','failure passes outward through '+n,'E3-c, B07',dd,'failure')
# ---------- (b) pre-entry
E='E3-d table'
def pe(i,why,doc,cause,obs='both'): add('preentry.'+i,'pre-entry',why,E,doc,'pre-entry '+cause,obs)
for m,g in (('W',{'C':9}),('C',{'W':9}),('both',{})):
    x=base(); x['grant']=g; pe('missing-required-grant.'+m,'no '+m+' in the grant',x,'missing-required-grant')
L='linked-exact'
pe('visit-zero','selected visit 0 at a priced site',base(sel=['d','n0',0]),'visit-zero',L)
pe('unknown-occurrence.site','selected site is not written',base(sel=['d','nope',1]),'unknown-occurrence',L)
pe('unknown-occurrence.definition','selected definition is not written',base(sel=['nope','n0',1]),'unknown-occurrence',L)
AN={'n0':['case_of','n1','a',[],'n2'],'n1':['local','d.p'],'n2':lit('v1')}
pe('structural-selection.let','selects a let',rich(sel=['d','n0',1]),'structural-selection',L)
pe('structural-selection.analysis','selects an analysis',base(AN,sel=['d','n0',1]),'structural-selection',L)
pe('structural-selection.entry-plain','selects the entry of a plain definition that is not the top',base(ROW['call.ordinary.plain'][0],{'g':PL},sel=['g','entry',1]),'structural-selection',L)
pe('structural-selection.entry-ruled','selects the entry of a ruled definition',rich(sel=['f','entry',1]),'structural-selection',L)
x=base(); x['offered']=['h9']; pe('unadmitted-handle','the offered handle is not in the map',x,'unadmitted-handle')
for b,n in (('option',2),('order',3),('truth',2)): pe('built-in-choice-redeclared.'+b,'declares '+b,base(decl=[['a',2],[b,n]]),'built-in-choice-redeclared')
pe('built-in-choice-redeclared.object','declares option in the object form',base(decl={'option':2}),'built-in-choice-redeclared')
pe('duplicate-choice-declaration','declares a twice',base(decl=[['a',2],['a',2]]),'duplicate-choice-declaration')
for loc in ('input','literal','builtin','literal-unused'):
  for c,ent,cause in (('missing',['case','zz',2,0,'v1'],'choice-descriptor-outside-program'),('count',['case','a',3,0,'v1'],'choice-descriptor-outside-program'),('range',['case','a',2,2,'v1'],'root-case-number-out-of-range')):
    for deep in (0,1):
      pool={'c':ent}; lab='c'
      if deep: pool['w']=['tuple',['v1','c']]; lab='w'
      if loc=='input': x=base({'n0':lit('v1')},pool=pool,x=lab)
      elif loc=='literal': x=base({'n0':lit(lab)},pool=pool)
      elif loc=='builtin': x=base(pool=pool,bp=[lab])
      else: x=base({'n0':lit('v1')},{'g':{'parameters':['q'],'root':'b','sites':{'b':lit(lab)}}},pool=pool)
      pe('%s.%s.%s%s'%(cause,c,loc,'.deep' if deep else ''),'%s fault at %s root%s'%(c,loc,', below a tuple' if deep else ''),x,cause)
CA={'n0':['case','a',0,'n1'],'n1':lit('v1')}
def site0(v,**k): s={**CA,'n0':v}; return base(s,**k)
pe('undeclared-choice','forms a case of a choice not declared',site0(['case','zz',0,'n1']),'undeclared-choice')
pe('case-number-out-of-range','forms a.2 of two',site0(['case','a',2,'n1']),'case-number-out-of-range')
pe('case-number-out-of-range.count-zero','forms a case of a choice of count zero',site0(['case','a',0,'n1'],decl=[['a',0]]),'case-number-out-of-range')
def an(b,e,**k):
    s={'n0':['case_of','n1','a',b,e],'n1':['local','d.p']}
    for q in [z[1] for z in b]+([e] if e else []): s[q]=lit('v1')
    return base(s,**k)
x=an([],'z'); x['program']['definitions']['d']['sites']['n0'][2]='zz'
pe('undeclared-analysis-choice','analysis of a choice not declared',x,'undeclared-analysis-choice')
pe('duplicate-branch-number','two branches of number 0',an([[0,'b0'],[0,'b1'],[1,'b2']],None),'duplicate-branch-number')
pe('branch-number-out-of-range','a branch of number 2 of two',an([[0,'b0'],[1,'b1'],[2,'b2']],None),'branch-number-out-of-range')
pe('incomplete-case-coverage','no else and number 1 missing',an([[0,'b0']],None),'incomplete-case-coverage')
pe('incomplete-case-coverage.unused','the same in a definition nobody calls',base(defs={'g':{'parameters':['q'],'root':'n0','sites':{'n0':['case_of','n1','a',[],None],'n1':lit('v1')}}}),'incomplete-case-coverage')
def head(pt,decl=None,params=('q',),rules=None):
    return base(defs={'f':ruled(rules if rules is not None else [{'patterns':pt,'body':'b'}],{'b':lit('v1')} if rules!=[] else {},params)},decl=decl)
pe('empty-rule-definition','a definition with no rules',head(None,rules=[]),'empty-rule-definition')
pe('rule-head-arity.few','a head shorter than the parameters',head([['var','x']],params=('q','r')),'rule-head-arity')
pe('rule-head-arity.many','a head longer than the parameters',head([['var','x'],['var','y']]),'rule-head-arity')
pe('duplicate-pattern-variable','one variable twice in a head',head([['var','x'],['con','a',0,[['var','x']]]],params=('q','r')),'duplicate-pattern-variable')
pe('undeclared-pattern-choice','pattern of a choice not declared',head([['con','zz',0,[]]]),'undeclared-pattern-choice')
pe('undeclared-pattern-choice.deep','the same one level down',head([['con','a',0,[['con','zz',0,[]]]]]),'undeclared-pattern-choice')
pe('pattern-alternative-out-of-range','pattern a.2 of two',head([['con','a',2,[]]]),'pattern-alternative-out-of-range')
x=base(AN,prof='a3a-pair'); pe('missing-operation-row.analysis','an analysis under a3a-pair',x,'missing-operation-row')
x=base(defs={'f':RL},prof='a3a-pair'); pe('missing-operation-row.rule-selection','an unused ruled definition under a3a-pair',x,'missing-operation-row')
def sv(i,why,doc,n,obs='both'): add('several.'+i,'several grounds',why,'E3-d counts',doc,'exit 2 count %d'%n,obs)
sv('two-kinds','no W and an unadmitted handle',(lambda x:(x.update(offered=['h9'],grant={}),x)[1])(base()),2)
sv('same-kind','two uses of a missing row',base({**AN,'n2':['case_of','n3','a',[],'n4'],'n3':lit('v1'),'n4':lit('v1')},prof='a3a-pair'),2)
sv('option-twice','option/2 declared twice: three grounds',base(decl=[['option',2],['option',2]]),3)
sv('visit-zero-and-unknown','visit 0 of an unknown site',base(sel=['d','nope',0]),2,L)
sv('visit-zero-and-structural','visit 0 of a let',rich(sel=['d','n0',0]),2,L)
sv('paths','one faulty case reached along two paths of a root',base(pool={'c':['case','a',2,2,'v1'],'w':['tuple',['c','c']]},x='w'),2)
sv('builtin-twice','one faulty label twice in builtin_pool',base(pool={'c':['case','a',2,2,'v1']},bp=['c','c']),2)
sv('descriptor-and-range','unequal count and a number outside the stored count',base(pool={'c':['case','a',3,3,'v1']},x='c'),2)
sv('range-under-dup','range fault under a name declared twice',base(pool={'c':['case','a',2,2,'v1']},x='c',decl=[['a',2],['a',2]]),2)
def bomb(n,leaf):
    P={'x0':leaf}
    for k in range(1,n+1): P['x%d'%k]=['tuple',['x%d'%(k-1)]*2]
    return P
B='E3-d, contract 36'
add('bounds.shared-visits','bounds','offered and literal walk above 100,000 visits',B,base({'n0':lit('v1')},pool=bomb(17,['tuple',[]]),x='x17'),'exit 2')
add('bounds.shared-visits-below','bounds','65,535 visits are fine',B,base({'n0':lit('v1')},pool=bomb(15,['tuple',[]]),x='x15'),'return')
add('bounds.shared-visits-sum','bounds','offered and literal walks share the bound: 65,535 each',B,base({'n0':lit('x15')},pool=bomb(15,['tuple',[]]),x='x15'),'exit 2')
add('bounds.reserved-grounds','bounds','reserved walk above 100,000 grounds',B,base(pool=bomb(17,['case','a',2,2,'v1']),bp=['x17']),'exit 2')
add('bounds.reserved-paths-fine','bounds','many reserved paths over few labels are fine',B,base(pool=bomb(17,['tuple',[]]),bp=['x17']),'return')
big={'e':['tuple',[]]}; 
for k in range(100001): big['r%d'%k]=1000+k
bd=base(pool=big,bp=['z']); bd['pool'].pop('e'); bd['pool']['z']=['tuple',['r%d'%k for k in range(100001)]]
add('bounds.reserved-labels','bounds','reserved walk above 100,000 labels',B,bd,'exit 2')
# B14
SO={'k':['case_of','k1','a',[],'k2'],'k1':lit('v1'),'k2':lit('v1')}
for op in ('add','sub','compare','get','length'):
  for pos in ((0,1) if op!='length' else (0,)):
    for via in ('','let'):
      s=dict(SO); o='k'
      if via: s['l']=['let','l1','k']; s['l1']=lit('v1'); o='l'
      ar=[o,'z'] if pos==0 else ['z',o]
      if op=='length': s['n0']=['length',o]
      else:
        s['z']=lit('v1'); s['n0']=['get']+ar if op=='get' else ['prim',op,ar]
      add('live-analysis.%s.%d%s'%(op,pos+1,'.let' if via else ''),'live operand','an analysis as operand %d of %s%s'%(pos+1,op,' under a let' if via else ''),'E3-d B14',base(s),'exit 2 before entry')
live={**{k:v for k,v in SO.items()},'n':['length','k']}
def liverule(first): return base({'n0':['call','f',['n1']],'n1':['local','d.p']},{'f':ruled(first,{**live,'m':lit('v1')})})
add('live-analysis.rule-body','live operand','in the body of the first all-variable rule, of a reached definition','E3-d B14',liverule([{'patterns':[AX],'body':'m'},{'patterns':[['var','y']],'body':'n'}]),'exit 2 before entry')
add('live-analysis.dead-rule','live operand','only in a rule after an all-variable head: no refusal','E3-d B14',liverule([{'patterns':[['var','y']],'body':'m'},{'patterns':[['var','z']],'body':'n'}]),'return')
add('live-analysis.unreached-definition','live operand','only in a definition no call reaches: no refusal','E3-d B14',base(defs={'g':{'parameters':['q'],'root':'n','sites':live}}),'return')
# ---------- (c) document errors
def de(i,why,src,doc): add('doc.'+i,'document error',why,src,doc,'exit 2 document')
def ed(path,val=None,dele=False,b=None):
    x=copy.deepcopy(b or rich()); o=x
    for q in path[:-1]: o=o[q]
    if dele: del o[path[-1]]
    else: o[path[-1]]=val
    return x
A='E3-a offer paragraph, PI 18'
for k in rich(): de('missing.top.'+k,'top member '+k+' missing',A,ed([k],dele=True))
for k in rich()['context']: de('missing.context.'+k,'context member '+k+' missing',A,ed(['context',k],dele=True))
for k in ('canonical','hash','profile'): de('missing.descriptors.'+k,'descriptors member '+k+' missing',A,ed(['context','descriptors',k],dele=True))
for k in ('entry','definitions'): de('missing.program.'+k,'program member '+k+' missing',A,ed(['program',k],dele=True))
Dp=['program','definitions','d']; Fp=['program','definitions','f']
de('missing.definition.parameters','definition without parameters',A,ed(Dp+['parameters'],dele=True))
de('missing.definition.sites','definition without sites',A,ed(Dp+['sites'],dele=True))
de('missing.definition.root','neither root nor rules',A,ed(Dp+['root'],dele=True))
de('missing.rule.patterns','rule without patterns',A,ed(Fp+['rules',0,'patterns'],dele=True))
de('missing.rule.body','rule without body',A,ed(Fp+['rules',0,'body'],dele=True))
SC={'selection':['d','n4',1],'after':'hold','cause':'power'}
for k in SC: x=rich(sched=dict(SC)); del x['context']['schedule'][k]; de('missing.schedule.'+k,'schedule without '+k,'E3-e schedule',x)
for k,v in {'admission_mode':'program-choice-roots','rule_mode':'guard-free-first-match','guard_mode':'supplied-membership','reading':'metered','statement':None,'result_maps':{},'fixture_key':'B/S'}.items():
    de('removed.'+k,'the member '+k+' is refused',A,ed([k],v))
for n,q in {'top':[],'context':['context'],'descriptors':['context','descriptors'],'grant':['grant'],'program':['program'],'definition-plain':Dp,'definition-ruled':Fp,'rule':Fp+['rules',0]}.items():
    de('extra.'+n,'an unknown member in '+n,A,ed(q+['zz'],None))
de('extra.schedule','an unknown member in the schedule',A,rich(sched={**SC,'zz':None}))
de('extra.definition.conditions','guard member conditions',A,ed(Dp+['conditions'],[]))
de('extra.definition.result_check','guard member result_check',A,ed(Dp+['result_check'],None))
de('form.root-and-rules','both root and rules',A,ed(Fp+['root'],'b0'))
for k in ('batch','start'): de('form.'+k,k+' is a number',A,ed([k],1))
for k in ('context','pool','admissions','program'): de('form.'+k,k+' is an array',A,ed([k],[]))
de('form.offered','offered is an object',A,ed(['offered'],{}))
for k in ('admission','admission_map','build','export','program','scope'): de('form.context.'+k,'context.'+k+' is a number',A,ed(['context',k],1))
for k in ('canonical','hash','profile'): de('form.descriptors.'+k,k+' is a number',A,ed(['context','descriptors',k],1))
de('form.descriptors','descriptors is an array',A,ed(['context','descriptors'],[]))
de('value.export','export other than b','PI 25',ed(['context','export'],'c'))
de('value.scope','scope other than serial-root','PI 25',ed(['context','scope'],'parallel'))
de('value.schedule','schedule string other than the one allowed','E3-e',ed(['context','schedule'],'none'))
de('form.schedule','schedule is a number','E3-e',ed(['context','schedule'],1))
de('form.grant.null','grant is null','E3-a',ed(['grant'],None))
de('form.grant.array','grant is an array','E3-a',ed(['grant'],[]))
for k in 'WC': de('form.grant.'+k,k+' is a string','PI 31',ed(['grant',k],'9')); de('form.grant.%s.null'%k,k+' is null, not absent','PI 31',ed(['grant',k],None))
Q='PI 29-30, E3-a'
de('offered.none','no offered handle',Q,ed(['offered'],[])); 
x=rich(); x['admissions']['h1']='v1'; x['offered']=['h0','h1']; de('offered.two','two offered handles',Q,x)
de('offered.form','the handle is a number',Q,ed(['offered'],[1]))
de('admissions.dangling','an offered mapping without a pool entry','E3-d',ed(['admissions'],{'h0':'nope'}))
de('admissions.dangling-unoffered','a mapping not offered without a pool entry','E3-d',ed(['admissions'],{'h0':'v2','h1':'nope'}))
de('admissions.form','a mapping to a number',Q,ed(['admissions'],{'h0':2}))
de('builtin.form','builtin_pool is a string','E3-a',ed(['builtin_pool'],'v1'))
de('builtin.null','builtin_pool is null','E3-a',ed(['builtin_pool'],None))
de('builtin.element','builtin_pool holds a number','E3-a',ed(['builtin_pool'],[1]))
de('builtin.unresolved','a builtin_pool label without a pool entry','E3-a',ed(['builtin_pool'],['nope']))
Q='E3-a pool, contract 34'
def po(e): x=rich(); x['pool'].update(e); return x
for n,e in {'natural.width-short':['natural',2,'101'],'natural.width-long':['natural',4,'101'],'natural.width-zero':['natural',0,''],'natural.digit':['natural',3,'121'],'natural.high-zero':['natural',3,'110'],'natural.zero-two':['natural',2,'00'],'natural.arity':['natural',3],'natural.width-form':['natural','3','101'],'natural.digits-form':['natural',1,1],
   'tuple.unresolved':['tuple',['nope']],'tuple.form':['tuple','v1'],'tuple.element':['tuple',[1]],'tuple.arity':['tuple',['v1'],['v2']],
   'case.unresolved':['case','a',2,0,'nope'],'case.arity':['case','a',2,'v1'],'case.count-form':['case','a','2',0,'v1'],'case.number-form':['case','a',2,'0','v1'],'case.name-form':['case',1,2,0,'v1'],'case.payload-form':['case','a',2,0,1],
   'unknown-form':['list',['v1']],'string':'v1','null':None,'object':{},'empty-array':[]}.items(): de('pool.'+n,'pool entry '+json.dumps(e),Q,po({'q':e}))
de('pool.cycle.self','a tuple that holds itself',Q,po({'q':['tuple',['q']]}))
de('pool.cycle.long','a cycle of a tuple and a case',Q,po({'q':['tuple',['r']],'r':['case','a',2,0,'q']}))
for n,e in {'numeral':{'q':2},'binary':{'q':['natural',2,'01']},'tuple':{'q':['tuple',['v1']],'r':['tuple',['v1']]},'case':{'q':['case','a',2,0,'v1'],'r':['case','a',2,0,'v1']},'empty-tuple':{'q':['tuple',[]],'r':['tuple',[]]}}.items():
    de('pool.repeat.'+n,'two labels for one '+n+', off every root',Q,po(e))
Q='E3-a names, PI 32'
for m,c in zip('.(),⟨⟩',('dot','open','close','comma','left','right')):
    de('choice-name.%s.pair'%c,'choice name with '+m+', pair form',Q,ed(['declarations'],[['a',2],['b'+m,1]]))
    de('choice-name.%s.object'%c,'choice name with '+m+', object form',Q,ed(['declarations'],{'a':2,'b'+m:1}))
de('declarations.form','declarations is a string',Q,ed(['declarations'],'a'))
de('declarations.null','declarations is null',Q,ed(['declarations'],None))
de('declarations.pair-one','a pair with one member',Q,ed(['declarations'],[['a',2],['b']]))
de('declarations.pair-three','a pair with three members',Q,ed(['declarations'],[['a',2],['b',1,1]]))
de('declarations.pair-name','a pair whose name is a number',Q,ed(['declarations'],[['a',2],[1,1]]))
de('declarations.pair-count','a count that is a string, pair form',Q,ed(['declarations'],[['a',2],['b','1']]))
de('declarations.object-count','a count that is a string, object form',Q,ed(['declarations'],{'a':2,'b':'1'}))
Q='E3-a definitions, PI 56'
de('entry.unknown','entry names no definition',Q,ed(['program','entry'],'nope'))
de('entry.form','entry is a number',Q,ed(['program','entry'],1))
de('entry.ruled','the entry is a ruled definition','E3-a, contract 19',(lambda x:(x['program'].update(entry='f'),x)[1])(rich()))
x=base({'n0':lit('v1')},params=()); de('entry.nullary','the entry has no parameter',Q,x)
de('entry.binary','the entry has two parameters',Q,base(params=('p','q')))
def dk(new):
    x=rich(); D=x['program']['definitions']; D['f2']=None; del D['f2']; D[new]={'parameters':['q'],'root':'n0','sites':{'n0':lit('v1')}}; return x
de('name.definition.empty','empty definition key',Q,dk('')); de('name.definition.dot','definition key with a dot',Q,dk('g.h'))
de('name.site.empty','empty site key',Q,base({'':lit('v1')},root='')); de('name.site.dot','site key with a dot',Q,base({'a.b':lit('v1')},root='a.b')); de('name.site.entry','a site called entry',Q,base({'entry':lit('v1')},root='entry'))
def par(ps,rul=False):
    x=base(); x['program']['definitions']['f']=ruled([{'patterns':[['var','x%d'%i] for i in range(len(ps))],'body':'b'}],{'b':lit('v1')},ps) if rul else {'parameters':ps,'root':'b','sites':{'b':lit('v1')}}; return x
for r in (0,1):
    s='.ruled' if r else ''; t=' in a ruled definition' if r else ''
    de('name.parameter.empty'+s,'empty parameter name'+t,Q,par([''],r)); de('name.parameter.dot'+s,'parameter name with a dot'+t,Q,par(['a.b'],r)); de('name.parameter.entry'+s,'parameter called entry'+t,Q,par(['entry'],r)); de('name.parameter.repeat'+s,'two equal parameter names, never read'+t,Q,par(['q','q'],r)); de('name.parameter.site'+s,'parameter with the name of a site'+t,'PI 14',par(['b'],r))
de('name.variable.empty','empty variable name',Q,head([['var','']])); de('name.variable.dot','variable name with a dot',Q,head([['var','a.b']]))
for n,v in {'parameters.form':(Dp+['parameters'],'p'),'parameters.element':(Dp+['parameters'],[1]),'sites.form':(Dp+['sites'],[]),'root.form':(Dp+['root'],1),'rules.form':(Fp+['rules'],{}),'rule.form':(Fp+['rules',1],[]),'patterns.form':(Fp+['rules',0,'patterns'],{}),'body.form':(Fp+['rules',0,'body'],1),'definition.form':(Fp,[])}.items():
    de('form.'+n,n+' of the wrong form',Q,ed(*v))
de('form.definitions','definitions is an array',Q,ed(['program','definitions'],[]))
Q='E3-a tree, PI 56'
de('site.root-missing','root names no site',Q,ed(Dp+['root'],'nope')); de('site.body-missing','rule body names no site',Q,ed(Fp+['rules',0,'body'],'nope'))
def st(new,**k): return base({'n0':['local','d.p'],**new},**k)
BAD={'let':['let','m1','nope'],'call':['call','g',['nope']],'tuple':['tuple',['nope']],'case':['case','a',0,'nope'],'case_of-subject':['case_of','nope','a',[],'m1'],'case_of-branch':['case_of','m1','a',[[0,'nope'],[1,'m2']],None],'case_of-else':['case_of','m1','a',[],'nope'],'prim':['prim','add',['m1','nope']],'get':['get','m1','nope'],'length':['length','nope']}
def dead(sites,root='n0',**k):
    ss=dict(sites)
    j=json.dumps(sites)
    for m in ('m1','m2','m3'):
        if '"%s"'%m in j and m not in ss: ss[m]=lit('v1')
    return base({'n0':['local','d.p']},{'g':PL,'u':{'parameters':['q'],'root':root,'sites':ss}},**k)
for n,v in BAD.items(): de('site.child-missing.'+n,'a child of %s that is not written'%n,Q,dead({'n0':v}))
de('site.disconnected','a site on no path from the root',Q,st({'n9':lit('v1')}))
de('site.disconnected.ruled','a site on no path from a rule body',Q,ed(Fp+['sites','n9'],lit('v1')))
for n,v in {'tuple':['tuple',['m1','m1']],'get':['get','m1','m1'],'call':['call','k',['m1','m1']],'let':['let','m1','m1'],'case_of':['case_of','m1','a',[],'m1'],'branches':['case_of','m2','a',[[0,'m1'],[1,'m1']],None]}.items():
    x=dead({'n0':v}); x['program']['definitions']['k']={'parameters':['q','r'],'root':'b','sites':{'b':['local','k.q']}}
    de('site.shared.'+n,'one child at two positions of '+n,Q,x)
de('site.shared.two-parents','one child under two parents',Q,dead({'n0':['tuple',['a1','a2']],'a1':['length','m1'],'a2':['length','m1']}))
de('site.shared.two-prims','one child under two prims',Q,dead({'n0':['prim','add',['a1','a2']],'a1':['prim','add',['m1','m2']],'a2':['prim','add',['m1','m3']]}))
de('site.shared.rules','one body for two rules',Q,(lambda x:(x['program']['definitions']['f']['rules'][1].update(body='b0'),x['program']['definitions']['f']['sites'].pop('b1'),x['program']['definitions']['f']['sites'].update(b0=lit('v1')),x)[3])(rich()))
de('site.cycle','a site below itself',Q,dead({'n0':['tuple',['m1','n0']]})); de('site.cycle.prim','a prim whose own argument it is',Q,dead({'n0':['prim','add',['n0','n0']]}))
add('accept.prim-shared','accepted','the two positions of one prim name the same child',Q,base({'n0':['prim','add',['n1','n1']],'n1':['local','d.p']}),'return')
Q='E3-a definitions, scope'
def fdead(expr,**k): return dead(expr,**k)
de('scope.local.unknown','a local that names no binder',Q,dead({'n0':['local','u.nope']}))
de('scope.local.other-definition','a local that names a parameter of another definition',Q,dead({'n0':['local','d.p']}))
de('scope.local.no-dot','a local without its definition name',Q,dead({'n0':['local','q']}))
de('scope.let.own-initializer','a let binder in its own initializer',Q,dead({'n0':['let','a','m1'],'a':['local','u.n0']}))
de('scope.let.outside','a let binder after the let',Q,dead({'n0':['tuple',['a','b']],'a':['let','m1','m2'],'b':['local','u.a']}))
de('scope.branch.subject','a branch binder in the subject',Q,dead({'n0':['case_of','a','a',[[0,'m1']],'m2'],'a':['local','u.n0.b0']}))
de('scope.branch.else','a branch binder in the else',Q,dead({'n0':['case_of','m1','a',[[0,'m2']],'a'],'a':['local','u.n0.b0']}))
de('scope.branch.other-arm','a branch binder in another arm',Q,dead({'n0':['case_of','m1','a',[[0,'m2'],[1,'a']],None],'a':['local','u.n0.b0']}))
de('scope.branch.by-number','a branch binder named by case number in place of position',Q,dead({'n0':['case_of','m1','a',[[1,'a']],'m2'],'a':['local','u.n0.b1']}))
de('scope.rule.other-rule','a variable of another rule',Q,ed(Fp+['sites','b1'],['local','f.r0.x']))
de('scope.rule.parameter','a parameter read in a ruled body',Q,ed(Fp+['sites','b1'],['local','f.q']))
am=ruled([{'patterns':[['var','b0']],'body':'r0'}],{'r0':['case_of','s','a',[[0,'a']],'e'],'s':lit('v1'),'a':['local','f.r0.b0'],'e':lit('v1')})
de('scope.ambiguous','a written name of two binders in scope','PI 14, 68',base(defs={'f':am}))
de('scope.literal','a literal without a pool entry',Q,dead({'n0':lit('nope')})); 
Q='E3-a calls, PI 56'
def zero(use):
    x=dead({'n0':['call','z',[]]} if use else {'n0':lit('v1')}); x['program']['definitions']['z']={'parameters':[],'root':'b','sites':{'b':lit('v1')}}; return x
de('call.nullary','a call of a definition without parameters, unreached',Q,zero(1)); add('accept.nullary-unused','accepted','a definition without parameters that nobody calls',Q,zero(0),'return')
de('call.few','fewer arguments than parameters',Q,(lambda x:(x['program']['definitions'].update(g={'parameters':['q','r'],'root':'b','sites':{'b':['local','g.q']}}),x)[1])(dead({'n0':['call','g',['m1']]})))
de('call.many','more arguments than parameters',Q,dead({'n0':['call','g',['m1','m2']]})); de('call.none','no argument for one parameter',Q,dead({'n0':['call','g',[]]}))
de('call.few-ruled','fewer arguments than parameters of a ruled definition',Q,(lambda x:(x['program']['definitions'].update(g=ruled([{'patterns':[['var','x'],['var','y']],'body':'b'}],{'b':lit('v1')},['q','r'])),x)[1])(dead({'n0':['call','g',['m1']]})))
de('call.unknown','a call of a definition not written',Q,dead({'n0':['call','nope',['m1']]}))
Q='E3-a forms, descriptor syntax'
for n,v in {'loop':['for','m1','m2','m3'],'divmod':['prim','divmod',['m1','m2']],'prim-unknown':['prim','mul',['m1','m2']],'guard':['call','g',['m1'],{}],'bare-add':['add','m1','m2'],'bare-sub':['sub','m1','m2'],'bare-compare':['compare','m1','m2'],'unknown':['zz','m1'],'empty':[],'string':'m1','object':{},
  'local-arity':['local','u.q','m1'],'local-form':['local',1],'literal-arity':['literal'],'literal-form':['literal',1],'let-arity':['let','m1'],'let-form':['let','m1',1],'call-arity':['call','g'],'call-args-form':['call','g','m1'],'tuple-form':['tuple','m1'],'tuple-element':['tuple',[1]],'tuple-arity':['tuple',['m1'],['m2']],
  'case-number-form':['case','a','0','m1'],'case-arity':['case','a',0],'case-name-form':['case',1,0,'m1'],
  'case_of-no-else':['case_of','m1','a',[[0,'m2'],[1,'m3']]],'case_of-else-form':['case_of','m1','a',[],1],'case_of-branches-form':['case_of','m1','a',{},'m2'],'case_of-branch-arity':['case_of','m1','a',[[0]],'m2'],'case_of-branch-number':['case_of','m1','a',[['0','m2']],'m3'],'case_of-choice-form':['case_of','m1',1,[],'m2'],
  'prim-one':['prim','add',['m1']],'prim-three':['prim','add',['m1','m2','m3']],'prim-flat':['prim','add','m1','m2'],'prim-get':['prim','get',['m1','m2']],'get-arity':['get','m1'],'get-three':['get','m1','m2','m3'],'length-arity':['length','m1','m2'],'length-form':['length',1]}.items():
    de('form.site.'+n,'site '+json.dumps(v),Q,dead({'n0':v}))
for n,v in {'two-children':['con','a',0,[['var','x'],['var','y']]],'unknown':['wild'],'var-arity':['var'],'var-form':['var',1],'con-arity':['con','a',0],'con-child':['con','a',0,['var','x']],'con-number':['con','a','0',[]],'con-name':['con',1,0,[]],'string':'x','literal':['literal','v1']}.items():
    de('form.pattern.'+n,'pattern '+json.dumps(v),'E3-a, contract 74',head([v]))
Q='E3-a selection'
for n,v in {'string':'d.n0','two':['d','entry'],'four':['d','entry',1,1],'definition':[1,'entry',1],'occurrence':['d',1,1],'visit':['d','entry','1'],'null':None}.items(): de('selection.'+n,'selection '+json.dumps(v),Q,ed(['selection'],v))
Q='E3-e schedule'
def sc(**k): return rich(sched={**SC,**k})
for n,v in {'unknown-definition':['nope','n4',1],'unknown-site':['d','nope',1],'let':['d','n0',1],'entry-of-other':['f','entry',1],'visit-zero':['d','n4',0],'form':'d.n4','two':['d','n4'],'visit-form':['d','n4','1'],'definition-form':[1,'n4',1]}.items(): de('schedule.'+n,'schedule selection '+json.dumps(v),Q,sc(selection=v))
de('schedule.analysis','schedule names an analysis',Q,base(AN,sched={**SC,'selection':['d','n0',1]}))
de('schedule.phase','schedule after another word',Q,sc(after='stage')); de('schedule.phase-form','schedule after is a number',Q,sc(after=1)); de('schedule.cause-form','schedule cause is a number',Q,sc(cause=1))
Q='PI 18 reader'
g=raw(rich())
def rp(a,b): assert g.count(a)>=1,a; return g.replace(a,b,1)
for n,why,b in (('empty','no bytes',b''),('only-space','spaces only',b' \n'),('cut','the last bracket missing',g[:-2]+b'\n'),('trailing','a second value after the document',g[:-1]+b'{}\n'),('top-array','the document is an array',b'[]\n'),
  ('escape','a backslash in a string',rp(b'"admission":"A0"',b'"admission":"\\u0042"')),('escape-quote','an escaped quote in a string',rp(b'"admission":"A0"',b'"admission":"\\""')),('control','a tab inside a string',rp(b'"admission":"A0"',b'"admission":"\t"')),('utf8-lone','a lone byte 0x80',rp(b'"admission":"A0"',b'"admission":"\x80"')),('utf8-overlong','an overlong form',rp(b'"admission":"A0"',b'"admission":"\xc0\xaf"')),('utf8-surrogate','a surrogate',rp(b'"admission":"A0"',b'"admission":"\xed\xa0\x80"')),('utf8-above','above U+10FFFF',rp(b'"admission":"A0"',b'"admission":"\xf4\x90\x80\x80"')),('utf8-name','bad bytes in a member name',rp(b'"v0"',b'"\xff"')),
  ('bom','a byte order mark',b'\xef\xbb\xbf'+g),('leading-zero','natural 02',rp(b'"v2":2',b'"v2":02')),('negative','-2',rp(b'"v2":2',b'"v2":-2')),('fraction','2.0',rp(b'"v2":2',b'"v2":2.0')),('exponent','2e0',rp(b'"v2":2',b'"v2":2e0')),('plus','+2',rp(b'"v2":2',b'"v2":+2')),('true','the word true',rp(b'"v0":0',b'"v0":true')),('trailing-comma','a comma before a bracket',rp(b'["h0"]',b'["h0",]')),('single-quote','single quotes',rp(b'"v0"',b"'v0'")),('form-feed','a form feed between tokens',rp(b'"v0":',b'"v0":\x0c')),
  ('repeat.top','a top member twice',rp(b'"batch":"B"',b'"batch":"B","batch":"B"')),('repeat.pool','a pool label twice',rp(b'"v0":0',b'"v0":0,"v0":0')),('repeat.site','a site key twice',rp(b'"n4":["local","d.p"]',b'"n4":["local","d.p"],"n4":["local","d.p"]')),('repeat.definition','a definition key twice',rp(b'"definitions":{',b'"definitions":{"g":{"parameters":["q"],"root":"n0","sites":{"n0":["local","g.q"]}},"g":{"parameters":["q"],"root":"n0","sites":{"n0":["local","g.q"]}},')),('repeat.grant','W twice',rp(b'"W":1000',b'"W":1000,"W":1000')),('repeat.admissions','a handle twice',rp(b'"h0":"v2"',b'"h0":"v2","h0":"v2"')),('repeat.declarations','a name twice in the object form',rp(b'"declarations":[["a",2]]',b'"declarations":{"a":2,"a":2}'))):
    de('reader.'+n,why,Q,b)
def deep(n):  # n open containers in all, in the extra-free place of a tuple of patterns: a pattern of nested cons
    x=['var','x']
    for _ in range(n): x=['con','a',0,[x]]
    return head([x])
def depth(b):
    m=c=0; s=False
    for ch in b:
        if ch==34: s=not s
        elif not s and ch in b'[{': c+=1; m=max(m,c)
        elif not s and ch in b']}': c-=1
    return m
k=0
while depth(raw(deep(k+1)))<=64: k+=1
add('accept.depth','accepted','%d open containers'%depth(raw(deep(k))),Q,deep(k),'return')
de('reader.depth','%d open containers'%depth(raw(deep(k+1))),Q,deep(k+1))
de('reader.length','above 8,000,000 bytes','E3-a, PI 10',g[:-1]+b' '*(8000002-len(g))+b'\n')
add('accept.empty-labels','accepted','empty choice name, label, handle, batch and start','E3-a',(lambda x:(x.update(batch='',start='',offered=[''],admissions={'':''}),x['pool'].update({'':7}),x['declarations'].append(['',1]),x)[3])(rich()),'return')
Q='E3-d order'
add('order.document-before-ground','order','a document error and a ground: the document error',Q,ed(['grant'],{},b=ed(Dp+['sites','n9'],lit('v1'))),'exit 2 document')
add('order.ground-before-live','order','one ground and a live analysis operand: the report',Q,(lambda x:(x.update(grant={}),x)[1])(base({'n0':['length','k'],**SO})),'pre-entry missing-required-grant')
if __name__=='__main__':
    out=sys.argv[1]; os.makedirs(out,exist_ok=True)
    assert len(DOC)==len(R)
    for r in R:
        if len(DOC[r['id']])<3000000 or 1: open(os.path.join(out,r['id']+'.json'),'wb').write(DOC[r['id']])
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'reasons.jsonl'),'w').write(''.join(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n' for r in R))
    from collections import Counter; print(len(R),Counter(r['group'] for r in R))
