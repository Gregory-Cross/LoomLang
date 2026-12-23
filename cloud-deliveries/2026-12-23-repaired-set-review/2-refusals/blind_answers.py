import json,sys,os,hashlib
B=sys.argv[1]
T={'E':open(B+'/EDITION.md').read(),'P':open(B+'/PROGRAM-INPUT.md').read(),'C':'\n'.join(v for v in json.load(open(B+'/descriptor.json'))['contract'].values())}
Q={ # id:(source,verbatim)
'members':('E',"In the start document the top-level object, its context, descriptors, grant and program, each definition and each rule admit only the members that this edition names or keeps from PI 15 and 19–31. This edition's exclusions still apply. Any other member is a document error."),
'nomodes':('E',"Omit fixture_key, statement and result_maps as well as the three mode fields and reading. Reject their presence."),
'nomodes2':('E',"Reject admission_mode, rule_mode, guard_mode, reading, loop, divmod, guards, nullary calls and answer adapters."),
'modeC':('C',"Any such field beside either name is a document error."),
'arity':('E',"Check scope, unique resolution, tree shape and positive matching call arity."),
'calldef':('P',"Each visited call must name a definition with as many parameters as arguments, and each visited literal must name a catalogue entry."),
'tool':('P',"A breach is a tool error."),
'dead':('E',"Resolve every head, body and constructor, including dead ones."),
'rulescope':('P',"A rule's variables are in scope only in its body, which sees no parameter."),
'branchscope':('P',"A branch binder is in scope only in its branch body."),
'onebinder':('P',"At each visited site a local's written name must identify exactly one binder in scope"),
'subj':('E',"Subjects and else do not see the arm binding."),
'let':('P',"Evaluate the initializer site, bind it to this let's site, evaluate the body site."),
'docfirst':('E',"Validate document first, including syntax, references, scope, arity and walk limits."),
'utf8':('P',"Each must be strict UTF-8 encoding Unicode scalar values."),
'ctrl':('P',"Bytes below 0x20 are forbidden inside strings."),
'canon':('P',"The reader accepts objects, arrays, strings without escape sequences, naturals written as canonical decimal numerals, and `null`."),
'byte':('P',"A reader refusal reports the first byte after which no suffix could make the document valid, or the end offset if input ended too soon."),
'ptr':('P',"The JSON Pointer names the pending or just-completed child."),
'trail':('P',"Trailing input names the root."),
'deep':('P',"A scalar under 64 open containers is legal. Opener 65 gives a reader tool error."),
'grantobj':('E',"a required grant object containing any subset of W and C with natural values"),
'grantground':('E',"Count absence of W, C or both once."),
'strings':('P',"They are copied into each event's `start_context`."),
'sched':('E','with just these fields. Use the supplied physical cause string c.'),
'schedreq':('E',"Require a known priced definition and occurrence, including the actual top entry, and a positive natural visit. Reject an unknown or structural target, zero visit, unsupported phase or unavailable hook as a document error before entry."),
'schednever':('E',"A legal target or phase never reached causes no stop."),
'refs':('E',"Require all references, acyclicity and unique content even off root."),
'bin':('E',"Binary s has exactly w positive-length low-bit-first digits, high digit one except single zero."),
'binC':('C',"w positive, exactly w digits 0 or 1"),
'mark':('E',"As an exception for declared choice names only, a declared choice name must contain none of the marks `.`, `(`, `)`, `,`, `⟨` and `⟩`. A breach is a document error."),
'nodot':('P',"Definition, occurrence, parameter and variable names contain no `.`."),
'keep':('E',"Preserve PI’s name restrictions."),
'nonempty':('E',"Definition keys, site keys, parameter names and pattern variable names are not empty."),
'parsite':('P',"the document check refuses a parameter that has the name of a site of its definition"),
'walk':('E',"The bounds stand in contract 36: 100,000 visits for the offered and literal roots together, with repetitions, and for the reserved roots 100,000 labels, each counted once, and separately 100,000 grounds."),
'walkC':('C',"The first excess is a tool error."),
'unary':('E',"one plain unary entry"),
'entryroot':('P',"The entry has a root."),
'entryrules':('P',"A definition with rules can't be the entry."),
'ctx':('E',"Bind batch/start, one serial-root context, export b"),
'forms':('E','["prim",op,[left,right]] for add, sub and compare'),
'noreport':('P',"A fault for which the pages define no report in the document's convention is a tool error."),
'tree':('E',"Keep PI 53’s tree and scope rule except that the two positions of one prim argument list may name the same child."),
'b14':('E',"At each live Add, Sub, Compare and get inspect both operands, and at each live length inspect its operand, peeling any sequence of let bodies. A resulting analysis gives exit 2 and no records even with zero work."),
'b14live':('E',"Within reached definitions visit the plain tree or all rule bodies through the first all-variable head inclusive, including alternatives regardless of predicted outcomes."),
'one':('E',"One yields only its report, no debit, sample or projection."),
'line':('E',"With one ground emit exactly one line with keys batch, start, observer, kind and report."),
'several':('E',"Several produce an exact-count diagnostic, exit 2, void prefix."),
'ordsel':('E',"Ordinary ignores selection faults after syntax."),
'unkocc':('E',"An absent definition or site is unknown."),
'struct':('E',"A known let, analysis or non-entry definition’s entry is structural."),
}
for k,(s,t) in Q.items(): assert t in T[s],k
# name: ([(error, place, sentences)], note)
A={}
def ref(n,err,place,ss,note=''): A[n]=dict(kind='refused',errors=[dict(error=err,place=place,sentences=ss.split())],note=note)
ref('a-call-has-no-argument-too-few','call gives 1 argument, g has 2 parameters','f.x','arity calldef tool')
ref('a-call-names-a-definition','call of a definition that is not written','f.x','calldef tool')
ref('a-dead-rule-body-reads-an-unbound-local','f.r1.u is no variable of rule 1 (its variable is y)','f.w','dead rulescope onebinder tool','the rule is dead, both heads are all variables')
ref('a-form-of-three-bytes-that-is-too-long','E0 80 is no start of strict UTF-8','byte 11, pointer /batch','utf8 byte ptr','byte 10 (E0) can still be completed by A0..BF, so the byte is 11, not 10')
ref('a-grant-is-required','no member grant','top-level object','grantobj','tension: PI also has "Configuration refusals cover an absent required grant", which a reader could take for a missing-required-grant report; the word "object" in E3-a and "Count absence of W, C or both once" put the ground inside a grant that is there')
ref('a-literal-names-an-entry','literal names no pool entry','f.x','calldef refs tool')
ref('a-literal-outside-the-pool-precedes-a-missing-grant','literal names no pool entry','f.x','calldef refs docfirst tool','one ground beside it (missing-required-grant), which does not count: document first')
ref('a-number-is-no-string','context.build is a numeral','/context/build','strings','table of PI: these members are strings')
ref('a-numeral-in-quotes-is-no-natural','grant.W is a string','/grant/W','grantobj')
ref('a-rule-body-does-not-see-another-rule','rule 1 reads the variable of rule 0','f.e','rulescope onebinder tool')
ref('a-rule-has-no-other-member','member guard in a rule','f, rule 0','members')
ref('a-schedule-has-no-other-member','member extra in the schedule','/context/schedule','sched')
ref('a-schedule-names-its-cause','schedule has no cause','/context/schedule','sched')
ref('a-slot-of-the-pool-names-an-entry','slot names no pool entry','/pool/t slot 0','refs')
ref('a-stop-names-a-written-site','target d.y is not written','/context/schedule/selection','schedreq')
ref('a-stop-names-no-analysis','target d.x is an analysis, structural','/context/schedule/selection','schedreq')
ref('a-subject-does-not-see-the-arm-binding','subject reads f.x.b0','f.y','subj branchscope tool')
ref('a-wrong-arity-precedes-a-missing-grant','call gives 2 arguments, f has 1 parameter','f.x','arity calldef docfirst tool','one ground beside it (missing-required-grant)')
ref('add-is-written-as-prim','node add is no form of this edition','d.x','forms noreport','no sentence says outright that another node form is a document error on these two names; it follows from the closed list with "Use" and from the fallback sentence of PI. Consequence only: y and z then hang on no known form')
ref('an-arm-does-not-see-another-arms-binding','arm at position 1 reads f.x.b0, the binder of position 0','f.e','branchscope tool')
ref('an-initializer-does-not-see-its-own-let','initializer reads f.x','f.y','let onebinder tool','the scope of a let binder is given only by the order of evaluation in the node table')
ref('an-unbound-local-precedes-a-missing-grant','local f.p, f has only q','f.x','onebinder docfirst tool','one ground beside it (missing-required-grant)')
ref('binary-digits-are-0-and-1','digit 2','/pool/n','binC bin','E3-a says only digits; "0 or 1" stands in contract 34')
ref('binary-has-a-digit','width 0','/pool/w','bin binC')
ref('choice-name-has-no-dot-written-as-an-object','declared name a.b has a dot','/declarations','mark')
ref('definition-key-has-no-dot','definition key f.g','/program/definitions','nodot keep tool')
ref('equal-cases-in-the-pool-are-refused','c and k hold one value','/pool','refs','choice a is undeclared, but both cases are unrooted: no ground')
ref('offered-and-literal-walks-share-one-bound','65,535 + 65,535 = 131,070 visits','the roots h and d.x','walk walkC docfirst','each root alone stays under the bound')
ref('parameter-has-no-dot','parameter q.r','f','nodot keep tool')
ref('parameter-has-not-the-name-of-a-site','parameter x and site x','f','parsite keep')
ref('parameter-is-not-empty','parameter ""','f','nonempty')
ref('pattern-variable-is-not-empty','variable ""','f, rule 0','nonempty')
ref('reader-no-control-byte','byte 09 in a string','byte 108, pointer /context/build','ctrl byte ptr')
ref('reader-no-leading-zero','digit after a leading 0','byte 277, pointer /pool/n','canon byte ptr','0 alone is a numeral, so the byte is that of the 1; the page does not say outright whether a digit after 0 is a bad digit of the numeral or a bad delimiter after it; byte and pointer are the same either way')
ref('reader-no-overlong-form','C0 starts no strict UTF-8','byte 108, pointer /context/build','utf8 byte ptr')
ref('reader-nothing-after-the-document','{ after the document','byte 523, empty pointer','trail byte')
ref('reserved-grounds-have-a-bound','65,536 paths with 2 grounds each = 131,072 grounds','/builtin_pool','walk walkC docfirst','without the bound it is still exit 2, as several grounds: the count is then 131,072')
ref('site-key-has-no-dot','site key a.b','f','nodot keep tool')
ref('the-context-has-no-other-member','member extra','/context','members')
ref('the-descriptors-have-no-other-member','member extra','/context/descriptors','members')
ref('the-entry-has-no-rules','entry d has rules','d','entryrules entryroot unary')
ref('the-entry-has-one-parameter','entry d has 2 parameters','d','unary')
ref('the-export-is-b','export c','/context/export','ctx')
ref('the-grant-has-no-other-member','member E','/grant','members')
ref('the-pool-has-no-cycle','t -> c -> t','/pool','refs')
ref('the-scope-is-serial-root','scope parallel','/context/scope','ctx')
ref('there-are-no-result-maps','member result_maps','top-level object','nomodes members')
ref('there-is-no-guard-mode','member guard_mode','top-level object','nomodes nomodes2 modeC')
ref('there-is-no-loop','node for','f.x','nomodes2 noreport','consequences only: y, z, u hang on no known form and u reads the loop binder')
ref('there-is-no-reading','member reading','top-level object','nomodes nomodes2')
ref('there-is-no-rule-mode','member rule_mode','top-level object','nomodes nomodes2 modeC')
ref('there-is-no-statement','member statement (null)','top-level object','nomodes','present with null is still present')
ref('two-fields-share-no-site','tuple names site y twice','d.y','tree tool')
for n,p in [('the-first-operand-of-add-is-an-analysis','d.x operand 1 (d.k)'),('the-second-operand-of-compare-is-an-analysis','d.x operand 2 (d.k)'),('the-second-operand-of-sub-is-an-analysis','d.x operand 2 (d.k)')]: ref(n,'B14: an operand is an analysis',p,'b14')
ref('the-screen-passes-a-head-that-is-partly-a-variable','B14: the operand of length is an analysis','f.b (f.o)','b14 b14live','head 0 has one variable and one constructor, so it is not all-variable and rule 1 is live')
CTX='P'
def rep(n,cat,cause,locus,extra,ss,only=None,note='',start=None,batch='freeze'):
    L={}
    for obs in ('ordinary','linked-exact'):
        if only and obs!=only: L[obs]='run'; continue
        L[obs]=json.dumps(dict(batch=batch,start=start or n,observer=obs,kind='pre-entry',report=dict(category=cat,cause=cause,detail=cause,phase='pre-entry',subject=dict(kind='program',program=CTX),locus=locus,**extra)),sort_keys=True,separators=(',',':'),ensure_ascii=False)
    A[n]=dict(kind='report',ground=cause,lines=L,sentences=['one','line']+ss.split(),note=note)
rep('report-a-branch-number-out-of-range','admission','branch-number-out-of-range',dict(kind='occurrence',definition='d',occurrence='x'),dict(choice='a',position=1,alternative=2,count=2),'')
rep('report-a-choice-declared-twice','admission','duplicate-choice-declaration',dict(kind='declaration',declaration_position=1),dict(choice='a'),'')
rep('report-a-definition-without-rules','admission','empty-rule-definition',dict(kind='definition',definition='f'),{},'')
rep('report-a-head-that-is-too-short','admission','rule-head-arity',dict(kind='rule-head',definition='f',rule=1),dict(expected=2,observed=1),'',start='short',batch='e3')
rep('report-a-literal-in-an-uncalled-definition','admission','choice-descriptor-outside-program',dict(kind='literal',definition='f',occurrence='x',reference='c',site='f.x'),dict(alternative=0,catalogue_reference='c',choice='z',count=2,path=['c']),'')
rep('report-a-missing-row-for-rules','profile','missing-operation-row',dict(kind='definition',definition='f'),dict(operation='rule-selection',profile='a3a-pair'),'')
rep('report-a-missing-work-grant-alone','configuration','missing-required-grant',dict(kind='export',export='b'),{},'grantground')
rep('report-a-number-out-of-range-below-a-reserved-root','admission','root-case-number-out-of-range',dict(kind='builtin',reference='o'),dict(alternative=2,catalogue_reference='c',choice='a',count=2,path=['o','c']),'')
rep('report-a-selected-definition-is-unknown','configuration','unknown-occurrence',dict(kind='selection',selection=['f','x',1]),{},'ordsel unkocc','linked-exact')
rep('report-a-selected-let-is-structural','admission','structural-selection',dict(kind='selection',selection=['d','x',1]),{},'ordsel struct','linked-exact')
rep('report-an-analysis-of-no-choice','admission','undeclared-analysis-choice',dict(kind='occurrence',definition='d',occurrence='x'),dict(choice='z'),'')
N={'a-stop-at-the-hold-of-a-refused-event-gives-way':'entry pays 1, d.x is refused for work before any hold; "A legal target or phase never reached causes no stop.": ends in a work cut, not in an interruption','a-stop-that-is-never-reached-changes-nothing':'visit 2 of a site reached once: returns','reader-64-open-containers':'64 containers open at most: legal; f is uncalled'}
D=B+'/new-documents'; cnt={}
chk={json.loads(l)['file'][:-5]:json.loads(l) for l in open('blind-check.jsonl')}
out=open('blind-answers.jsonl','w')
for f in sorted(os.listdir(D)):
    n=f[:-5]; a=A.pop(n,None) or dict(kind='run',note=N.get(n,''))
    c=chk[n]; k=a['kind']
    if 'reader' in c: assert k=='refused' and str(c['reader'][0]) in a['errors'][0]['place'],n
    else:
        ks={(c.get('both') or c[o])['outcome'] for o in('ordinary','linked-exact')}
        assert (k=='report' and 'report' in ks) or ks=={k},(n,ks,k)
        for o in('ordinary','linked-exact'):
            x=c.get('both') or c[o]
            if k=='report' and x['outcome']=='report': assert x['grounds'][0][0]==a['ground']
    cnt[k]=cnt.get(k,0)+1
    out.write(json.dumps(dict(document=n,**a),ensure_ascii=False)+'\n')
assert not A,list(A); out.close()
json.dump({k:dict(source={'E':'EDITION.md','P':'PROGRAM-INPUT.md','C':'descriptor contract'}[s],text=t) for k,(s,t) in Q.items()},open('blind-sentences.json','w'),ensure_ascii=False,indent=0)
print(cnt)
