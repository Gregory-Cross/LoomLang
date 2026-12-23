# Run from delivery dir with argument pointing at the directory of pinned inputs.
import sys,json,re,hashlib,collections,pathlib
P=pathlib.Path(sys.argv[1]); O=pathlib.Path(__file__).resolve().parent
ep=P/'compiler/m2/editions/E3/EDITION.md'
dp=P/'compiler/m2/editions/E3/descriptor.json'
l=ep.read_text().splitlines(); d=json.loads(dp.read_text())
def ptr(p): return '/'+ '/'.join(str(k).replace('~','~0').replace('/','~1') for k in p)
def walk(v,p=()):
    if isinstance(v,dict):
        for k,x in v.items():yield from walk(x,p+(k,))
    elif isinstance(v,list):
        for k,x in enumerate(v):yield from walk(x,p+(k,))
    else: yield p,v
def exact(r,n=''):return ('SAME',r,n)
def part(r,n):return ('NONE-full',r,n)
def none(n):return ('NONE','',n)
def e(*nums):return 'EDITION:'+','.join(map(str,nums))
rows={l[i-1].split('|')[1].strip():i for i in range(23,48)}
# Each contract key is a quoted external S3 line; its full object is not in scope.
# Cross-references below are same-scope excerpts of the prose, NOT verification of the external quotation.
cr={
'13':(9,19,49),'14':(65,67,69,71),'15':(7,11,15,140),'19':(9,140),'21':(140,),
'23':(140,),'24':(140,),'25':(140,),'26':(140,),'28':(9,140),'30':(7,11,13,15),
'32':(13,104),'34':(13,104),'36':(104,),'38':(75,77,81,98,102,104,106,108),
'42':(59,),'44':(59,),'46':(59,116),'48':(19,49),'50':(47,51,53,55),'52':(49,65,112),
'54':(30,31,49),'58':(15,67,106),'60':(67,),'62':(67,),'63':(67,),'64':(67,),'65':(67,),'66':(67,),
'68':(65,67,71),'70':(67,),'72':(67,128),'74':(15,69,106,126),'76':(26,65,),'78':(65,69,122),
'80':(69,),'82':(69,),'86':(69,116),'88':(69,71,116,122),'90':(25,49,63,65,69,112),
'92':(49,116,122,124,128),'94':(120,122,124),'96':(116,128),'100':(71,),
'102':(71,),'104':(11,71),'106':(71,),'108':(71,),'110':(71,),'112':(67,71),'114':(71,122),
'116':(71,128),'118':(), '119':(), '120':(), '121':(), '122':(), '123':(), '124':(), '125':(), '126':(), '127':(), '128':(), '130':(), '132':(75,108,112)
}
def mapleaf(p,v):
    k=p[0]; f=p[1] if len(p)>1 else ''
    if k=='rows':
        i=rows[f]; return exact(e(i),'Exact tariff/condition text (kind event inferred from numeric pair; null from structural/pre-entry).')
    if k=='row_sources':
        if p[2]=='S3R3':
            return part('EDITION:7; descriptor:/contract/'+str(v) if str(v) in d['contract'] else 'EDITION:7',
                        'External S3 line link, not a semantic table cell; underlying line not among allowed inputs.')
        if p[2]=='price':
            if v is None:return exact(e(rows[f]),'No price in structural/pre-entry row; null is schema notation, not independently sourced location.')
            return part(e(19,rows[f]),'Price prose corroborates row but does not certify D695 location. D695 files not admitted.')
        if v is None:return none('Null ancestry marker: pages do not specify row-by-row predecessor link inventory.')
        if p[3]=='locations':
            q=d[k][f][p[2]]['locations'][p[4]]; file=q['file']
            if (P/file).is_file():
                ref=f'{file}:{q["line"]}-{q["through"]}'
                lines=(P/file).read_text().splitlines()
                if q['through']<=len(lines):
                    return part(ref+'; '+e(rows[f]),'Referenced range exists in pinned page; semantic provenance must still distinguish predecessor vs E3. No page fixes this precise metadata triple as a table mapping.')
                return none(f'Named metadata range beyond supplied file: {ref}.')
            return none(f'External predecessor location {file}:{q["line"]}-{q["through"]} not an allowed input; no semantic contradiction inferred.')
        return none('External predecessor union line not attested by the allowed pages.')
    if k=='contract':
        nums=cr.get(f,())
        return part(e(*nums) if nums else '', 'Embedded S3 service text; external SPEC-A3-R3 line/hash cannot be checked. Listed prose covers aspects only, not whole scalar or arbitrary referenced documents.')
    if k=='sources':
        if f=='PI':
            if p[2]=='file': return exact('EDITION:11; reference/ocaml/PROGRAM-INPUT.md:1','Named document exists; not proof of exact revision.')
            return part('EDITION:11; reference/ocaml/PROGRAM-INPUT.md:1','Descriptor pins a DIFFERENT PI digest from the pinned page; possible historical pin, current source provenance unresolved.')
        return none('External source file/digest metadata not supplied; mentions/abbreviations in EDITION are not literal hash attestation.')
    if k=='S':
        return exact(e(53),'Ordered first matching interval; literal expression or endpoints as written, condition token decoded by S_encoding.')
    if k=='S_encoding':return exact(e(53),'Written if/otherwise clauses, inclusive intervals; tokens are schema names.')
    if k=='argument_witness':
        return exact(e(65,122),'Contract /76 and /78 additionally spell producer checks.') if f in ('analysis','let','call','scope') else part(e(65,26),'See contract /68, /76, /78 for exact per-form/ticket detail; page gives general producer rule, some detail implicit.')
    if k=='arithmetic':
        return exact(e(53,55),'Sequence position maps to ordered prose; no new fee.')
    if k=='arithmetic_domain': return exact(e(53))
    if k=='binding':return part(e(9,11,116,136),'Independent pins explicit; full named checklist, including producer, and separate build/replay scope not verbatim on page.')
    if k=='closure': return exact(e(140))
    if k=='compare':return exact(e(30,31,49))
    if k=='comparison':return exact(e(116),'Exit 0 understood only for complete recorded comparison; pre-entry exception per 77.')
    if k=='domain':return exact(e(13,19))
    if k=='edition':return exact('EDITION:1')
    if k=='failure':return part(e(55,67,69,122,124,128),'Internal vs controlled exits present; exact "first detector", raw S2/actual cleanup, drain order not fully specified on page.')
    if k=='names':
        if f=='lifetime':return part(e(59),'Durable key agreement; detailed index coherency through teardown in REFERENCE:10 and descriptor contract /44.')
        if f=='wire' and len(p)>2 and p[2]==2:return exact(e(59),'Array token and builtin words supplied on page; descriptor schema does not enumerate words.')
        return exact(e(59,55,36),'Shared index inferred across all natural producers; REFERENCE:10.')
    if k=='observers':return exact(e(77,116))
    if k=='offer':
        if f=='bounds':return exact('EDITION:104; reference/ocaml/PROGRAM-INPUT.md:68','A04 also embedded in descriptor contract /36, 100000 each; count reservations differently.')
        if f=='limits':return exact(e(11),'Image total bytes incl LF; boundary behavior not encoded in this numeric leaf.')
        if f=='natural' or f=='compound':return exact(e(13))
        if f=='choices' or f=='indices' or f=='roots' or f=='declarations':return exact(e(13,104),'PI:32 confirms object or ordered pairs.')
        return exact(e(11,102)) if f!='builtin_pool' else exact(e(11))
    if k=='order':return part(e(49,51),'Formation and binary timing explicit; selectors in /selectors, selector header timing only implicit in prose.')
    if k=='populations':
        return part(e(140),'Page points back to descriptor; individual population membership only enumerated in descriptor contract /25 or /26, external source not supplied.')
    if k=='predecessor': return none('Exact predecessor digest absent; QUESTIONS:8 records open E2 closing dependency.')
    if k=='preentry':
        if f=='loci':
            cause=p[3]
            hits=[i for i in range(81,99) if cause in l[i-1]]
            return exact(e(*hits),'Cause/category/locus mnemonic agrees; extras and nested field schema only in page, not carried in mnemonic.')
        return exact(e(75,77,100,108,112),'Order and outcomes explicit; descriptor synopsis omits full report bytes.')
    if k=='prerequisites':
        return part(e(9,rows[v]),'Named row and exact-union directive agree; explicit per-form dependency link absent from prose for this leaf (check union mechanically).')
    if k=='priority':return exact(e(19,51))
    if k=='profiles':
        if p[2]=='rows':return part(e(9,rows[v]),'Form/row union and counts proved mechanically; individual profile membership not directly listed in one prose sentence.')
        if p[2]=='forms': return exact(e(9))
        if p[2]=='call':return exact(e(15,26))
        if p[2]=='entry':return exact(e(11))
        if p[2]=='choices' or p[2]=='constants':return exact(e(9,13))
        if p[2]=='reading':return exact(e(11,116),'null means no reading here, not a wire null member.')
        if p[2]=='meaning_manifest':return exact(e(9,116,126))
        if p[2]=='step':return exact(e(9,140),'Profile correspondence inferred by names and coverage; contract /19 explicit.')
        return none('Profile metadata not repeated in page.')
    if k=='projection':
        if f=='bounds':return part(e(116,128),'Projection limits only as contract /46, /110; no numeric depth/expanded or encoded record bound in supplied prose.')
        if f=='context':return exact(e(116,126))
        if f=='private':return exact(e(116))
        if f=='content':return exact(e(116))
        if f=='ordinary' or f=='linked' or f=='reader':return exact(e(116,124))
    if k=='revision':return exact(e(3))
    if k=='rule':return exact(e(9,19))
    if k=='schedule':
        if f=='object' and p[2]=='selection':return exact(e(120),'Scheduler positive visit distinct from observer selection zero-ground.')
        return exact(e(120,122),'Closed schedule after names and hook meanings, not necessarily wire field schema completeness.')
    if k=='selectors':return exact(e(33,34,35,36,37,51),'GET and LENGTH source phases corroborate; E3 summary supersedes legacy applicability.') if f in ('index','retention') else part(e(33,34,35,36,37,51),'Descriptor details phase checks (Stage/WorkCheck) beyond prose table; GET/LENGTH pages also specify them.')
    if k=='standing':return exact(e(3,140))
    if k=='suffix':return exact(e(128))
    if k=='syntax':
        if f=='unsupported':return exact(e(11))
        if f=='sites':return exact(e(15))
        if f=='definitions':return exact(e(11,15))
        if f=='entry':return exact(e(11))
        if f=='repetition':return exact(e(15))
    if k=='widths':return exact(e(19))
    if k=='work_short':return exact(e(53),'Status and expression specified in prose; summary depends on S and implicit definitions.')
    return none('No equivalence located.')
def tsv(s):
    return str(s).replace('\t',' ').replace('\n','\\n').replace('\r','\\r')
def tab(path,header,rs):
    with path.open('w',encoding='utf-8',newline='\n') as f:
        f.write('\t'.join(header)+'\n')
        for r in rs:f.write('\t'.join(tsv(s) for s in r)+'\n')
def excerpt(ref):
    if ref.startswith('EDITION:'):
        nums=ref.split(';')[0].split(':')[1]
        if not nums:return ''
        ans=[]
        for n in nums.split(','):
            if n.isdigit():ans.append(n+': '+l[int(n)-1])
        return ' | '.join(ans)
    return ''
leaves=list(walk(d))
out=[]; stats=collections.Counter()
for i,(p,v) in enumerate(leaves,1):
    s,r,n=mapleaf(p,v);stats[s]+=1
    out.append((i,ptr(p),json.dumps(v,ensure_ascii=False),s,r,n))
for chunk in range(0,len(out),150):tab(O/f'descriptor-{chunk+1:04d}-{min(chunk+150,len(out)):04d}.tsv',('ID','JSON Pointer','SOURCE value','INFERENCE disposition','SOURCE reference','INFERENCE notes'),out[chunk:chunk+150])
print('Scalar leaves:', len(out),stats)
def empty(v,p=()):
    if isinstance(v,(dict,list)):
        if not v:yield ptr(p)
        for k,x in (v.items() if isinstance(v,dict) else enumerate(v)):yield from empty(x,p+(k,))
print('Empty container paths',list(empty(d)))
# Exact row-table agreement independently assert strings and row kind/price type.
for name,i in rows.items():
    _,key,pc,rule,_=[x.strip() for x in l[i-1].split('|')]
    dat=d['rows'][key]; assert rule==dat['rule'],key
    if ' / ' in pc: assert pc.split(' / ')==dat['price'] and dat['kind']=='event'
    else: assert pc==dat['kind'] and dat['price'] is None
print('All 25 row rules and price/class fields exact')
for name,x in d['profiles'].items():
    req=set().union(*(d['prerequisites'][f] for f in x['forms']))
    assert req==set(x['rows']) and len(x['rows'])==len(req)
    print(name,'forms',len(x['forms']),'rows',len(req),'priced',sum(d['rows'][k]['kind']=='event' for k in req))
for name,x in d['populations'].items():
    n=sum(len(a) for a in x.values());print(name,n,[(k,len(v)) for k,v in x.items()]);assert n=={'A-3a':30,'A-3b':82}[name]
print('descriptor canonical serialization',dp.read_bytes()==(json.dumps(d,sort_keys=True,ensure_ascii=False,separators=(',',':'))+'\n').encode())
print('PI descriptor hash',d['sources']['PI']['sha256'],'pinned actual',hashlib.sha256((P/'reference/ocaml/PROGRAM-INPUT.md').read_bytes()).hexdigest())
