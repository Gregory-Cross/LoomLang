"""Joins blind answers, stored words, repairs and dropped checks. Usage: python3 -I classify.py TESTS OUT.jsonl OUT.md"""
import json,sys,collections
T,OUT,MD=sys.argv[1:]
rd=lambda f:[json.loads(l) for l in open(f)]
A={a['document']:a for a in rd('blind-answers.jsonl')}; X={r['name']:r['decided'] for r in rd(T+'/expected.jsonl')}
Rp={r['document']:r for r in rd('repairs.jsonl')}; Mu=collections.defaultdict(list)
for m in rd('mutants.jsonl'): Mu[m['document']].append(m)
Sn=collections.defaultdict(list)
for s in rd(T+'/sentences.jsonl'):
    for t in s.get('tests',[]): Sn[t].append(s['words'])
B={ # class b: what is only the evaluator's
'there-is-no-reading':('reason','the words blame the pool list; the page refuses the member reading itself and says of builtin_pool "This list does not select the B8 reader"','none needed; correct the stored words, or: "A member `reading` or `statement` is refused on these names whatever else the document has."'),
'there-is-no-statement':('reason','the words say that statement belongs to a start with a reading; the page refuses the member itself','as for there-is-no-reading'),
'reserved-grounds-have-a-bound':('reason, place','the words speak of a walk of 100,000 entries; there are 18 labels, and what is too many are the 131,072 grounds. The label x15 comes from the evaluator\'s memo','"An excess of one of the three bounds is a document error with a message of its own, never the count of grounds. Which label it names isn\'t fixed."'),
'offered-and-literal-walks-share-one-bound':('place','the label x0 is where this walk stands at visit 100,001; another order names another label','the same sentence'),
'the-pool-has-no-cycle':('place','t -> c -> t: the words name t and the slot of c; c and the slot of t are as right','"Which entry of a cycle, or which of two equal entries, the message names isn\'t fixed."'),
'equal-cases-in-the-pool-are-refused':('place','the words name k, the later one; c is as right','the same sentence'),
'a-call-names-a-definition':('place','the words name /program/definitions/absent, a place the document does not have; the error stands in f.x','"A message for a document error gives the reason in the evaluator\'s own words. Neither the words nor the place are fixed, except the byte and the pointer of a reader refusal and the number of grounds."'),
}
FALL='the page states the requirement but not that a breach is a document error; that follows from the fallback of PROGRAM-INPUT.md ("no report ... is a tool error")'
D={ # class a, but the outcome needs a step
'a-grant-is-required':('TWO READINGS: "a required grant object" (E3-a) makes it a document error; "Configuration refusals cover an absent required grant" (PROGRAM-INPUT.md) could make it the report missing-required-grant','"A document without the member `grant` is a document error. The ground missing-required-grant is for a limit that is absent from the grant object."'),
**{k:(FALL,'"A node, pattern or pool entry of another form, and a value of another kind than the one named here, is a document error. So is another export or scope, and an entry with another number of parameters."') for k in('a-number-is-no-string','a-numeral-in-quotes-is-no-natural','add-is-written-as-prim','the-export-is-b','the-scope-is-serial-root','the-entry-has-one-parameter')},
'an-initializer-does-not-see-its-own-let':('only the order "evaluate the initializer, bind it, evaluate the body" gives the scope; subjects, else, arms and rule bodies have a sentence, an initializer has none','"An initializer does not see the binder of its own let."'),
}
WRONGS={'a-number-is-no-string':'the sentence on selection, which this document does not touch (it is context.build)','a-numeral-in-quotes-is-no-natural':'the sentence on selection; the document tests "with natural values" of the grant','an-arm-does-not-see-another-arms-binding':'"Subjects and else ..."; the document tests an arm'}
rows=[];C=collections.Counter()
for n,a in A.items():
    if a['kind']=='run': continue
    e=X[n]; r=dict(document=n,kind=a['kind'],**{'class':'b' if n in B else 'a'})
    r['blind']={k:a[k] for k in('errors','ground','note') if a.get(k)}
    r['stored']={o:e[o].get('words',e[o]['ending']) for o in e} if e['ordinary']!=e['linked-exact'] else e['ordinary'].get('words',e['ordinary']['ending'])
    if n in B: r['only_the_evaluators'],r['why'],r['proposed']=B[n]; r['words_matter']='yes: under --own-words a person sees only the stored words'
    if n in D: r['weak'],r['proposed']=D[n]
    if n in WRONGS: r['set_names_another_sentence']=WRONGS[n]
    r['repair']={o:Rp[n][o]['after'] for o in('ordinary','linked-exact')}; r['one_error_only']=all(Rp[n][o]['as_expected'] for o in('ordinary','linked-exact'))
    if Mu[n]: r['check_dropped']=[dict(mutant=m['mutant'],after=m['ordinary']['after'],seen_by_exit=m['ordinary']['seen_by_exit'] and m['linked-exact']['seen_by_exit'],seen_by_stored_words=m['ordinary']['seen_by_words'],**({'with_the_real_key':m['ordinary']['after_with_the_real_key']} if a['errors'][0]['place'].startswith('byte') else {})) for m in Mu[n]]
    rows.append(r); C[r['kind'],r['class']]+=1
open(OUT,'w').write(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
f=open(MD,'w'); p=lambda *x:print(*x,file=f)
p('# Places where only the evaluator speaks, or where the page needs a step\n\nWritten by `classify.py`. Class (a): outcome, place and reason follow from the page. Class (b): the outcome does, but the stored reason or place is only the evaluator\'s.\n')
p('| Class | refused | reports |\n|---|---|---|'); [p(f"| {k} | {C['refused',k]} | {C['report',k]} |") for k in 'abcd']
p('\n## Class (b)\n\n| Document | Only the evaluator\'s | Stored words | Why | PROPOSED sentence |\n|---|---|---|---|---|')
for r in rows:
    if r['class']=='b': p('| %s | %s | `%s` | %s | %s |'%(r['document'],r['only_the_evaluators'],r['stored'],r['why'],r['proposed']))
p('\n## Class (a), but the outcome needs a step\n\n| Document | What is missing | PROPOSED sentence |\n|---|---|---|')
for r in rows:
    if 'weak' in r: p('| %s | %s | %s |'%(r['document'],r['weak'],r['proposed']))
p('\n## A dropped check that the exit code does not show\n\nDecided evaluator with that one check taken out, called as the runner calls it.\n\n| Document | Dropped | Exit 2 with | Stored words show it |\n|---|---|---|---|')
nd=set()
for r in rows:
    for m in r.get('check_dropped',[]):
        if not m['seen_by_exit']: nd.add(r['document']); p('| %s | %s | `%s` | %s |'%(r['document'],m['mutant'],m['after'][2],'yes' if m['seen_by_stored_words'] else '**no**'))
p('\n%d documents.'%len(nd)); f.close()
print(C,'one error only:',sum(r['one_error_only'] for r in rows),'of',len(rows),'| exit code blind:',len(nd),sorted(nd),'| words blind too:',[r['document'] for r in rows for m in r.get('check_dropped',[]) if not m['seen_by_stored_words']])
print('mutants',len({m['mutant'] for v in Mu.values() for m in v}),'runs',sum(map(len,Mu.values())))
