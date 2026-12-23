# Run with pinned input directory. One row per segmented prose sentence or normative table row.
import pathlib,sys,json,re,collections
P=pathlib.Path(sys.argv[1]); O=pathlib.Path(__file__).resolve().parent
ep=P/'compiler/m2/editions/E3/EDITION.md'
l=ep.read_text().splitlines(); d=json.loads((ep.parent/'descriptor.json').read_text())
# Pipe-separated entries align with sentence ordinals. ~ means partial/summary; '-' no equivalent;
# + means contextual/standing or evidence statement, not a semantic prescription. Included for transparent coverage.
# c.N=contract/N; r.NAME=rows/NAME; p.NAME=preentry/NAME; all others paths displayed below.
M={
3:'standing|+|~schedule/target|c.112|c.100|~c.68|c.50|~binding|projection',
7:'~contract|~contract|+|c.15,c.30|c.30|c.30',
9:'~binding|~binding|binding|rule|~binding|prerequisites,profiles|profiles|profiles/a3a-pair/rows|profiles/a3b-pair/rows|profiles/a3b-pair/meaning_manifest,c.74|~binding|p.records',
11:'offer/format|offer/limits|~offer/limits|~offer/limits|~failure|~offer/limits|c.30,offer/grant,offer/key,syntax/entry|+|binding|syntax/unsupported,syntax/modes,c.15,c.30|c.30,preentry/order|~c.34|~c.38|~c.30|offer/builtin_pool|c.34|~c.30|offer/key|~syntax/modes,profiles|~syntax/modes|~c.38,c.34|~syntax/unsupported|~c.38|~offer/format|names/seed,c.42|binding,offer/key',
13:'c.34,offer/natural,offer/compound|c.34|c.34|c.34|c.34,c.36,offer/roots|profiles/a3a-pair/constants|c.34|c.34|offer/declarations|offer/indices,offer/choices,c.32|c.32|~c.32',
15:'syntax/definitions|~c.38|syntax/sites|syntax/repetition,profiles/a3a-pair/call,c.30,c.38|syntax/repetition|~c.58,c.74|c.58|c.74|c.74|c.58,c.74,c.34|syntax/repetition|syntax/repetition,c.30|syntax/repetition|~c.30,r.top.entry|~c.38|~c.38|~c.38|c.38|~c.38|~c.38|c.38|+|+',
19:'~row_sources|~contract|widths/bits|widths,r.tuple.form,c.50|priority|~widths',
49:'r.arguments.order|order,c.48,c.92|c.48,c.90|order,c.48|c.92|c.92|c.92|c.52|widths/h,c.48,c.52|r.add.wrong-kind,r.sub.wrong-kind,r.compare.wrong-kind,c.52|compare,c.54|c.54,r.compare.same-width|c.54,r.compare.different-width',
51:'priority,c.50|c.50|c.50|selectors/get|selectors/index|selectors/get|selectors/retention',
53:'arithmetic,arithmetic_domain|arithmetic|work_short,arithmetic|S/add|S/sub|S_encoding|~work_short|~work_short|~work_short|arithmetic|~arithmetic|arithmetic',
55:'c.50|c.50|c.50|c.50|c.50,names/hit|c.50|c.50|c.50',
59:'+|names/seed|names/seed|~names/wire,c.42|names/zero,c.44|names/zero,c.44|names/counter,names/first,c.44|names/keys,c.42|names/hit,c.44|c.42,c.46',
61:'+',
63:'c.132|c.90,c.92|c.76|c.132',
65:'c.90,c.132|c.76,c.78|c.132|c.68|argument_witness/analysis,c.76|argument_witness/analysis,c.76|argument_witness/let,c.76|argument_witness/call,c.68,c.76|c.76|argument_witness/check,c.78|argument_witness/check,c.78|argument_witness/assign,c.78|c.78,c.94',
67:'c.112,c.60|c.64|c.65|c.66|c.70|c.68,c.70|c.68|c.70|c.72|c.72',
69:'r.call.ordinary,c.78|c.78|c.80|c.80|c.80|c.80|c.82|r.match.unmatched,c.86|c.88|c.88|c.90|c.90|c.90,c.92',
71:'~c.100,c.102,c.106,c.110,c.112,c.116|c.100|c.106|c.102|c.88,c.106|c.110,c.112|c.102,c.110',
75:'+|c.38,preentry/order|c.38,preentry/order|c.38,preentry/many|c.38,preentry/one|c.38|preentry/order,c.132|preentry/B14,c.38,c.132',
77:'~preentry/records|preentry/records|~preentry/records,c.38|~preentry/loci|~preentry/records|~preentry/records|c.38|observers',
100:'profiles|preentry/legacy,c.38|~preentry/legacy',
102:'offer/grant|offer/grant|~preentry/loci/admission/unadmitted-handle,c.34|~c.34|~preentry/loci|c.38|~c.38,preentry/loci/configuration/visit-zero|~preentry/loci/configuration/unknown-occurrence|~preentry/loci/admission/structural-selection|r.top.entry|~c.38',
104:'~c.32,c.36,c.38|c.34|c.34,c.36|c.34|c.34|c.34|c.34,c.36|~preentry/loci/admission/choice-descriptor-outside-program|~preentry/loci/admission/choice-descriptor-outside-program|offer/bounds,c.36',
106:'c.34,c.32|c.36,c.38|c.38,c.58|~c.58|~c.58,c.34|c.74|~c.74|~c.74|~c.74|~c.74|c.58,c.38|~c.74|~c.58,c.74|~preentry/loci/profile/missing-operation-row,c.38|~preentry/loci/profile/missing-operation-row',
108:'preentry/many,c.38|preentry/one,c.38|preentry/order,c.132',
110:'+|~comparison|~comparison|~comparison|~comparison|~c.30|~preentry/loci|~preentry/loci|+',
112:'~preentry/B14,c.132|~c.132|~c.132|preentry/B14,c.132|c.132|~preentry/B14,c.132|c.132',
116:'binding|comparison|projection/private,c.92,c.96|c.96,projection/ordinary|projection/linked,c.96|projection/ordinary,c.86|projection/reader|~projection/context|projection/context|projection/reader|projection/private|~projection/ordinary|projection/ordinary,c.86|projection/content|projection/content|projection/content,projection/private|projection/linked,c.96',
118:'~c.50,c.52',
120:'schedule/default,schedule/object|schedule/object/cause|~projection/context|schedule/target|schedule/target,schedule/object/selection|schedule/unsupported,c.94|c.94|schedule/unreached',
122:'schedule/object/after|schedule/object/after,schedule/scheduled_stage,c.94|~c.92,c.94|c.94,c.92|schedule/scheduled_stage/hold,c.94|c.94|schedule/scheduled_stage/commit,c.94|c.94|c.94|c.94|c.78,c.94|c.94|suffix,c.92',
124:'priority|~c.92|schedule/object/cause|~c.94|c.92|c.50,c.94|~c.94|c.94|~c.94|c.94|~c.94|~projection/ordinary|projection/linked,c.96|schedule/target,projection/linked',
126:'~projection/context,c.30|names/zero|~projection/context,c.74,profiles/a3b-pair/meaning_manifest|syntax/unsupported',
128:'suffix/open,c.92|suffix/open,c.92|suffix/order,c.92|c.92|suffix/incomplete,c.92|suffix/incomplete,c.92|c.72,c.92|suffix/incomplete,c.96|~closure|~c.92|c.92,c.72|c.72',
132:'+|~priority,projection/linked|projection/content|~projection/ordinary|preentry/one,preentry/many|+|+|+|c.50|S_encoding|r.arguments.order,syntax/repetition|+|comparison|+|+|projection/content|+',
134:'+|+|names/zero|widths/h|argument_witness/analysis|preentry/B14|preentry/loci/profile/missing-operation-row|r.match.unmatched',
136:'+|+|+|~c.30|~profiles/a3b-pair,offer/builtin_pool,syntax/modes|names/seed|~names/seed|~c.30|~comparison|binding|binding|binding|+|+|+',
140:'c.15|populations,c.25,c.26|closure|~closure,c.21|closure|c.21|standing'
}
def expand(s):
    p=s.split('.')
    if p[0]=='c':return '/contract/'+p[1]
    if p[0]=='r':return '/rows/'+'.'.join(p[1:])
    if p[0]=='p':return '/preentry/'+p[1]
    return '/'+s
def obj(path):
    x=d
    for k in path.strip('/').split('/'):
        x=x[int(k)] if isinstance(x,list) else x[k]
    return x
rows=[]
for i,line in enumerate(l,1):
    if not line or line.startswith(('#','|---')):continue
    if line.startswith('|'):
        if i in (21,79):continue
        if 23<=i<=47:
            key=line.split('|')[1].strip()
            rows.append((str(i)+'a',line,'SAME','/rows/'+key,'Entire tariff row (kind, price, rule).'));continue
        cats=[a.strip() for a in line.split('|')]; category,cause=cats[1:3]
        paths=[f'/preentry/loci/{category}/{x}' for x in cause.split(' or ')]
        for p in paths:obj(p)
        rows.append((str(i)+'a',line,'NONE-full',', '.join(paths),'Category/cause/locus mnemonic matches; complete nested keys and extras are stated in prose but not encoded by descriptor.'));continue
    ss=re.split(r'(?<=[.!?]) (?=[A-Z*\x60])',line)
    codes=M[i].split('|')
    assert len(ss)==len(codes),(i,len(ss),len(codes),list(zip(ss,codes)))
    for j,(s,c) in enumerate(zip(ss,codes),1):
        if c in ('-','+'):
            stat='NONE' if c=='-' else 'CONTEXT'; paths=''
        else:
            stat='NONE-full' if c.startswith('~') else 'SAME'
            paths=', '.join(expand(z) for z in c.lstrip('~').split(','))
            for p in paths.split(', '):obj(p)
        rows.append((f'{i}.{j}',s,stat,paths,{'NONE-full':'Corroborating summary only; full sentence not demonstrably encoded by cited entry.', 'CONTEXT':'Definitions, standing, rationale or reported external trial/evidence; included but not counted as operative semantics.', 'NONE':'No equivalent identified.', 'SAME':'Corresponding entry or embedded contract; scoped comparison, no validation of external references.'}[stat]))
def tab(path,rs):
    with path.open('w',encoding='utf-8') as f:
        f.write('EDITION line.ordinal\tSOURCE whole sentence or table row\tINFERENCE disposition\tDescriptor path(s)\tINFERENCE reason\n')
        for r in rs:f.write('\t'.join(str(s).replace('\t',' ') for s in r)+'\n')
tab(O/'edition-sentences.tsv',rows)
print('Reverse all rows',len(rows),collections.Counter(r[2] for r in rows))
print('Operative rows',sum(r[2]!='CONTEXT' for r in rows))
