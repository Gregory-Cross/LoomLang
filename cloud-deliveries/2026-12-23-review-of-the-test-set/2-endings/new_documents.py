# new_documents.py EVALUATOR : writes new-documents/*.json and proposed.jsonl; the endings, exits and words are the decided evaluator's, read and
# checked here against what the page asks (column `asks`). rank 1: close before the freeze; rank 2: good to have.
import json,os,sys,copy
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','author','set')); import run
OUT=os.path.join(HERE,'new-documents'); os.makedirs(OUT,exist_ok=True)
for n in os.listdir(OUT): os.remove(os.path.join(OUT,n))
D=[]
def lit(l): return ['literal',l]
def doc(name,sites=None,root='x',defs=None,pool=None,W=99,C=99,decl=(),prof='a3b-pair',sel=None,sched='no-external-interruption',bp=(),inp='n',params=('p',)):
    P={'n':1}; P.update(pool or {})
    return {'batch':'freeze','start':name,'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':prof},'export':'b','program':'P','schedule':sched,'scope':'serial-root'},
      'pool':P,'admissions':{'h':inp},'offered':['h'],'grant':{'W':W,'C':C},'declarations':[list(z) for z in decl],
      'program':{'entry':'d','definitions':{'d':{'parameters':list(params),'sites':sites or {'x':['local','d.p']},'root':root},**(defs or {})}},'selection':sel or ['d','entry',1],'builtin_pool':list(bp)}
def new(name,rank,asks,why,change=None,text=None,**k):
    d=doc(name,**k)
    if change: change(d)
    raw=json.dumps(d,ensure_ascii=False,separators=(',',':'))
    if text: raw=text(raw)
    raw=raw.encode() if isinstance(raw,str) else raw
    D.append((name,rank,asks,why,raw))
def rules(rs,sites,params=('q',)): return {'parameters':list(params),'rules':[{'patterns':a,'body':b} for a,b in rs],'sites':sites}
def plain(sites,params=('q',),root='x'): return {'parameters':list(params),'sites':sites,'root':root}
V=['var','y']; A=('a',2)
# reports
R='report'
new('report-a-choice-declared-twice',1,R+' duplicate-choice-declaration','this cause never stands in a report of the set',decl=[A,A])
new('report-a-number-out-of-range-below-a-reserved-root',1,R+' root-case-number-out-of-range','neither this cause nor the locus kind builtin ever stands in a report of the set',pool={'c':['case','a',2,2,'n'],'o':['tuple',['c']]},bp=['o'],decl=[A])
new('report-an-analysis-of-no-choice',1,R+' undeclared-analysis-choice','this cause never stands in a report of the set',sites={'x':['case_of','y','z',[],'e'],'y':['local','d.p'],'e':lit('n')})
new('report-a-branch-number-out-of-range',1,R+' branch-number-out-of-range','this cause never stands in a report of the set',sites={'x':['case_of','y','a',[[0,'z'],[2,'u']],'e'],'y':['local','d.p'],'z':lit('n'),'u':lit('n'),'e':lit('n')},decl=[A])
new('report-a-definition-without-rules',1,R+' empty-rule-definition','this cause and the locus kind definition never stand in a report of the set (report-an-empty-rule-list has two grounds)',defs={'f':rules([],{})})
new('report-a-missing-row-for-rules',1,R+' missing-operation-row','the operation rule-selection and its locus never stand in a report of the set',prof='a3a-pair',defs={'f':rules([([V],'z')],{'z':lit('n')})})
new('report-a-missing-work-grant-alone',1,R+' missing-required-grant','the set has no grant without W but with C',change=lambda d:d.update(grant={'C':9}))
new('report-a-selected-let-is-structural',1,'return, linked-exact report structural-selection','the set selects no let and no analysis',sites={'x':['let','y','z'],'y':['local','d.p'],'z':['local','d.x']},sel=['d','x',1])
new('report-a-selected-definition-is-unknown',2,'return, linked-exact report unknown-occurrence','an unknown definition alone is never selected in the set',sel=['f','x',1])
new('report-a-literal-in-an-uncalled-definition',1,R+' choice-descriptor-outside-program','every literal counts as a root, also in a definition nobody calls; the set has a faulty one in the entry only',pool={'c':['case','z',2,0,'n']},defs={'f':plain({'x':lit('c')})})
# document errors
X='document error'
def ctx(k,v): return lambda d:d['context'].__setitem__(k,v)
new('the-context-has-no-other-member',1,X,'dropped check unseen',change=ctx('extra',1))
new('the-descriptors-have-no-other-member',2,X,'dropped check unseen',change=lambda d:d['context']['descriptors'].update(extra=1))
new('the-grant-has-no-other-member',1,X,'dropped check unseen',change=lambda d:d['grant'].update(E=1))
new('a-rule-has-no-other-member',1,X,'dropped check unseen; here a guard',defs={'f':rules([([V],'z')],{'z':lit('n')})},change=lambda d:d['program']['definitions']['f']['rules'][0].update(guard='z'))
S1={'selection':['d','x',1],'after':'hold','cause':'power'}
new('a-schedule-has-no-other-member',2,X,'dropped check unseen',sched={**S1,'extra':1})
new('there-is-no-rule-mode',1,X,'dropped check unseen; the set refuses admission_mode and fixture_key only',change=lambda d:d.update(rule_mode='guard-free-first-match'))
new('there-is-no-guard-mode',2,X,'as for rule_mode',change=lambda d:d.update(guard_mode='supplied-membership'))
new('there-is-no-statement',1,X,'as for rule_mode',change=lambda d:d.update(statement=None))
new('there-is-no-reading',1,X,'as for rule_mode',change=lambda d:d.update(reading='metered'))
new('there-are-no-result-maps',2,X,'as for rule_mode',change=lambda d:d.update(result_maps={}))
new('a-grant-is-required',1,X,'a missing grant is a document error, not the report of a missing amount',change=lambda d:d.pop('grant'))
new('the-export-is-b',1,X,'dropped check unseen',change=ctx('export','c'))
new('the-scope-is-serial-root',1,X,'dropped check unseen',change=ctx('scope','parallel'))
new('a-numeral-in-quotes-is-no-natural',1,X,'no document of the set has a value of the wrong form',change=lambda d:d['grant'].update(W='99'))
new('a-number-is-no-string',2,X,'no document of the set has a value of the wrong form',change=ctx('build',1))
new('a-schedule-names-its-cause',2,X,'missing members of the schedule are untested',sched={'selection':['d','x',1],'after':'hold'})
new('the-pool-has-no-cycle',1,X,'dropped check unseen, also for a cycle that no root reaches',pool={'t':['tuple',['c']],'c':['case','option',2,0,'t']})
new('a-slot-of-the-pool-names-an-entry',1,X,'dropped check unseen, off every root',pool={'t':['tuple',['absent']]})
new('equal-cases-in-the-pool-are-refused',2,X,'the set repeats numbers and tuples, no case',pool={'c':['case','a',2,0,'n'],'k':['case','a',2,0,'n']})
new('binary-digits-are-0-and-1',1,X,'dropped check unseen',pool={'n':['natural',2,'21']})
new('binary-has-a-digit',2,X,'dropped check unseen',pool={'w':['natural',0,'']})
new('choice-name-has-no-dot-written-as-an-object',1,X,'the set refuses one of the six marks, in the pair form; the four of ASCII and the object form are untested',change=lambda d:d.update(declarations={'a.b':2}))
new('definition-key-has-no-dot',1,X,'dropped check unseen',defs={'f.g':plain({'x':lit('n')})})
new('parameter-has-no-dot',2,X,'dropped check unseen',defs={'f':plain({'x':lit('n')},['q.r'])})
new('parameter-is-not-empty',2,X,'dropped check unseen',defs={'f':plain({'x':lit('n')},[''])})
new('parameter-has-not-the-name-of-a-site',1,X,'dropped check unseen; PROGRAM-INPUT.md, words on binders',defs={'f':plain({'x':lit('n')},['x'])})
new('site-key-has-no-dot',1,X,'dropped check unseen',defs={'f':plain({'a.b':lit('n')},root='a.b')})
new('pattern-variable-is-not-empty',2,X,'dropped check unseen',defs={'f':rules([([['var','']],'z')],{'z':lit('n')})})
new('the-entry-has-no-rules',1,X,'dropped check unseen',change=lambda d:d['program']['definitions'].update(d=rules([([V],'x')],{'x':lit('n')},['p'])))
new('the-entry-has-one-parameter',1,X,'dropped check unseen',params=['p','q'])
new('two-fields-share-no-site',1,X,'only the two positions of a prim may; the set tests get',sites={'x':['tuple',['y','y']],'y':['local','d.p']})
new('an-initializer-does-not-see-its-own-let',1,X,'dropped check unseen',defs={'f':plain({'x':['let','y','z'],'y':['local','f.x'],'z':lit('n')})})
new('a-subject-does-not-see-the-arm-binding',2,X,'dropped check unseen',defs={'f':plain({'x':['case_of','y','option',[[1,'z']],'e'],'y':['local','f.x.b0'],'z':lit('n'),'e':lit('n')})})
new('an-arm-does-not-see-another-arms-binding',1,X,'dropped check unseen',defs={'f':plain({'x':['case_of','y','option',[[1,'z'],[0,'e']],None],'y':['local','f.q'],'z':lit('n'),'e':['local','f.x.b0']})})
new('a-rule-body-does-not-see-another-rule',1,X,'dropped check unseen',defs={'f':rules([([['con','option',1,[V]]],'z'),([['var','w']],'e')],{'z':['local','f.r0.y'],'e':['local','f.r0.y']})})
new('a-literal-names-an-entry',1,X,'dropped check unseen, where no run comes',defs={'f':plain({'x':lit('absent')})})
new('a-call-has-no-argument-too-few',1,X,'the set has one too many only',defs={'f':plain({'x':['call','g',['y']],'y':['local','f.q']}),'g':plain({'x':['local','g.q']},['q','r'])})
new('a-call-names-a-definition',2,X,'dropped check unseen, where no run comes',defs={'f':plain({'x':['call','absent',['y']],'y':['local','f.q']})})
new('there-is-no-loop',1,X,'a form of older documents, where no run comes',defs={'f':plain({'x':['for','y','z','u'],'y':lit('n'),'z':lit('n'),'u':['local','f.x.y']})})
new('add-is-written-as-prim',2,X,'a form of older documents',sites={'x':['add','y','z'],'y':['local','d.p'],'z':lit('n')})
new('a-stop-names-a-written-site',1,X,'the set refuses structural targets, no unknown one',sched={**S1,'selection':['d','y',1]})
new('a-stop-names-no-analysis',2,X,'the set refuses a let and an inner entry',sites={'x':['case_of','y','option',[],'e'],'y':['local','d.p'],'e':lit('n')},sched=S1)
new('reader-nothing-after-the-document',1,X,'dropped check unseen',text=lambda r:r+'{}')
new('reader-no-control-byte',1,X,'dropped check unseen',change=ctx('build','a\tb'),text=lambda r:r.replace('\\t','\t'))
new('reader-no-leading-zero',1,X,'dropped check unseen',text=lambda r:r.replace('"n":1','"n":01'))
new('reader-no-overlong-form',2,X,'the set tests a surrogate only',text=lambda r:r.replace('"build":"B"','"build":"@"').encode().replace(b'@',b'\xc0\xaf'))
def deep(k):
    y=['var','y']
    for _ in range(k): y=['con','option',1,[y]]
    return y
new('reader-64-open-containers',2,'return','the bound is tested from above only; the words for 65 name the place at the evaluator, not at the compiled side',defs={'f':rules([([deep(28)],'x')],{'x':lit('n')})},sites={'x':['local','d.p']})
B={'x0':['case','z',1,1,'n']}
for i in range(1,17): B['x%d'%i]=['tuple',['x%d'%(i-1)]*2]
new('reserved-grounds-have-a-bound',1,X,'131,072 grounds over 18 labels: the bound of 100,000 on reserved grounds is untested',pool=B,bp=['x16'])
H={'x0':['tuple',[]]}
for i in range(1,16): H['x%d'%i]=['tuple',['x%d'%(i-1)]*2]
new('offered-and-literal-walks-share-one-bound',1,X,'65,535 visits below the input and as many below a literal: one bound for both together',pool=H,inp='x15',sites={'x':lit('x15')})
# operands
LA={'k':['case_of','u','truth',[],'v'],'u':['local','d.p'],'v':lit('n'),'w':lit('n')}
O='analysis as operand'
new('the-first-operand-of-add-is-an-analysis',2,O,'the set tests the second',sites={'x':['prim','add',['k','w']],**LA})
new('the-second-operand-of-sub-is-an-analysis',2,O,'the set tests the first',sites={'x':['prim','sub',['w','k']],**LA})
new('the-second-operand-of-compare-is-an-analysis',2,O,'the set tests the first',sites={'x':['prim','compare',['w','k']],**LA})
# endings
P2={'e':['tuple',[]],'t':['tuple',['n']],'c':['case','option',2,1,'n']}
new('cut-of-work-at-the-entry',1,'cut work','no cut at the entry: W is 0',W=0,C=0)
new('cut-of-work-at-a-local',2,'cut work','no cut at a local or a literal',W=1,C=0)
new('cut-of-work-in-get',1,'cut work','no cut at get',sites={'x':['get','y','z'],'y':lit('t'),'z':['local','d.p']},pool=P2,W=5)
new('cut-of-construction-in-length',1,'cut construction','no cut at length, whose construction is the width of the number of fields',sites={'x':['length','y'],'y':lit('t')},pool=P2,W=4,C=0)
new('cut-of-construction-in-compare',2,'cut construction','no cut of compare by construction',sites={'x':['prim','compare',['y','y']],'y':['local','d.p']},C=1)
new('cut-of-work-in-a-wrong-kind',1,'cut work','no cut at an operation of the wrong kind: work alone is checked',sites={'x':['prim','add',['y','z']],'y':lit('t'),'z':['local','d.p']},pool=P2,W=5)
F=rules([([['con','option',0,[]]],'z')],{'z':lit('n')})
NEST={'x':['length','a'],'a':['get','b','a1'],'a1':lit('n'),'b':['let','c','b1'],'b1':lit('n'),'c':['case','option',1,'g'],'g':['call','g',['h']],'h':['prim','compare',['i','i1']],'i':['call','f',['j']],'i1':lit('n'),'j':['local','d.p']}
new('a-failure-passes-every-kind-of-place',1,'failure','one failure inside compare, a call argument, a case, an initializer, get and length; the set passes through add, a tuple and a subject',sites=NEST,defs={'f':F,'g':plain({'x':['local','g.q']})})
T={'x':['get','y','z'],'y':lit('t'),'z':['local','d.p']}
new('stop-before-quote-at-get',1,'stop before-quote','no stop at get or length',sites=T,pool=P2,sched={**S1,'after':'before-quote'})
new('stop-commit-at-a-call-with-rules',1,'stop commit','no stop after the commit of a ruled call: no matcher line may come',sites={'x':['call','f',['y']],'y':['local','d.p']},defs={'f':rules([([V],'z')],{'z':lit('n')})},sched={**S1,'after':'commit'})
new('stop-hold-in-a-wrong-kind',1,'stop hold','no stop at an operation of the wrong kind',sites={'x':['prim','sub',['y','z']],'y':lit('t'),'z':['local','d.p']},pool=P2,sched=S1)
new('stop-commit-at-a-compare',2,'stop commit','no stop after the commit of compare',sites={'x':['prim','compare',['y','y']],'y':['local','d.p']},sched={**S1,'after':'commit'},sel=['d','x',1])
new('a-stop-that-is-never-reached-changes-nothing',1,'return','no document of the set has a stop that does not come',sched={**S1,'selection':['d','x',2]})
new('a-stop-at-the-hold-of-a-refused-event-gives-way',2,'cut work','the event is cut before its hold, so the cut stands',W=1,C=0,sched=S1)
if __name__=='__main__':
    ev=sys.argv[1]; rows=[]; bad=0
    for name,rank,asks,why,raw in D:
        open(os.path.join(OUT,name+'.json'),'wb').write(raw+b'\n')
        r=dict(name=name,rank=rank,why=why)
        for o in run.OBSERVERS:
            c,so,m=run.ask_evaluator(ev,raw,o); e=run.ending(c,so,m)
            want=asks.split(', linked-exact ')[-1 if o=='linked-exact' else 0]
            x=dict(ending=e,exit=c)
            if c: x['words']=m
            else:
                L=[json.loads(z) for z in so.decode().rstrip('\n').split('\n')]; last=L[-1]
                x['sha256']=run.sha(so); x['lines']=len(L)
                if last['kind']=='pre-entry':
                    x['report']={k:v for k,v in last['report'].items() if k not in('subject','phase','detail')}; e+=' '+last['report']['cause']
                else: x['projection']={k:v for k,v in last['projection'].items()}
            if e!=want: bad+=1; print('NOT AS ASKED',name,o,'asks',want,'found',e,m[:150])
            r[o]=x
        if r['ordinary']==r['linked-exact']: r['both']=r.pop('ordinary'); r.pop('linked-exact')
        rows.append(r)
    open(os.path.join(HERE,'proposed.jsonl'),'w').write(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
    print(len(D),'documents,',sum(r['rank']==1 for r in rows),'of rank 1,',bad,'not as asked')
