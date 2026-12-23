from pathlib import Path
import json,csv,re,hashlib,collections
p=Path(__file__).resolve().parent
samples=json.loads((p/'SAMPLES.json').read_text())
def read(name):
    with (p/name).open() as f:return list(csv.reader(f,delimiter='\t'))
defs=read('DEFINITIONS.tsv'); review=read('REVIEW.tsv'); quotes={(h,int(l)):(a,b) for h,l,a,b in read('QUOTES.tsv')}
heads=[s['head'] for s in samples]
assert heads==[r[0] for r in defs]==[r[0] for r in review]
assert len(heads)==len(set(heads))==40
assert len(quotes)==len(read('QUOTES.tsv'))
# Mechanical check of later head usage in the short definitions; normal forms
# include plain plurals and common irregular plural. Human check remains the
# source of judgments about ordinary words and other technical phrases.
def forms(h):
    if h=='theory':return ['theory','theories']
    if h=='carrier':return ['carrier','carriers']
    if h=='literal':return ['literal','literals']
    return [h,h+'s']
dep={}
for i,(h,d,e) in enumerate(defs):
    assert 0<len(d.split())<=30 and e
    forward=[g for g in heads[i+1:] if re.search(r'(?<![A-Za-z0-9_])(?:'+ '|'.join(map(re.escape,forms(g)))+r')(?![A-Za-z0-9_])',d,re.I)]
    assert not forward,(h,forward)
    dep[h]=[g for g in heads[:i] if re.search(r'(?<![A-Za-z0-9_])(?:'+ '|'.join(map(re.escape,forms(g)))+r')(?![A-Za-z0-9_])',d,re.I)]
source=(p.parent/'inputs/docs/design/DESIGN.md').read_text().splitlines()
counts=collections.Counter()
qrows=[]
table=[]
used=set()
for t,row in zip(samples,review):
    h=t['head']
    assert len(row)==1+len(t['samples'])
    table.append(f'### {h} — {len(t["samples"])} tested uses\n')
    table.append('| Literal occurrence ordinal | DESIGN line:column | Result | Reading at this use |\n|---:|---|---|---|')
    for s,no in zip(t['samples'],row[1:]):
        l=s['line']; c=s['column']; txt=s['line_text']
        assert txt==source[l-1]
        assert txt[c-1:c-1+len(s['surface'])]==s['surface']
        tag,note=no.split(': ',1)
        assert tag in {'FIT','OTHER','GRAMMAR'},no
        counts[tag]+=1
        table.append(f'| {s["occurrence"]} | L{l}:{c} | {tag} | {note} |')
        if tag!='FIT':
            a,b=quotes[(h,l)]; i=txt.index(a); j=txt.index(b,i)+len(b)
            assert i<=c-1<c-1+len(s['surface'])<=j,(h,l,a,b,c,txt[i:j])
            qrows.append((h,l,c,tag,txt[i:j],note))
            used.add((h,l))
    table.append('')
assert used==set(quotes),(used,set(quotes))
assert sum(counts.values())==199
ret=['# Forty words for mathematicians — card 0254',
     '','**SEALED — bounded author dictionary complete, independent review still owed.** Exactly 40 short definitions, 40 examples, and all 199 frozen sampled occurrences have individual contextual readings. The sample distinguishes 180 ordinary fits or fitted uses and 19 exceptions only if those counts are supported below; exact counts follow. No claim is made for all other appearances in the design. No compiler, source edit, native run, or owner decision.',
     '',f'**INFERENCE — executed sample results:** {counts["FIT"]} FIT, {counts["OTHER"]} OTHER (a different sense or a technical sense not established), {counts["GRAMMAR"]} ordinary grammatical use. No sampled wording forces a logical inconsistency of the design. This is author evidence, not an independent review or proof of all formal meanings.',
     '', 'SOURCE: all three named public blobs were acquired individually from Git at pinned commit `7bae139e15a710fc57c1136afbb8a795c8b267cc`; SHA-256 matched the supplied local checks and cloud copies. All paths and digests are recorded in INPUT_BINDINGS.json. DESIGN.md is exactly 3,021 physical lines; line addresses below refer to that copy. FRONT-PAGE.md and E3/EDITION.md supplement the reading, but sampling uses DESIGN only.',
     '', 'PROPOSED selection rule: forty high-friction names used in DESIGN that a first mathematical reader needs for meaning, written expressions, admissibility, evidence, execution, accounting or compilation.',
     '', '## Dictionary in reading order',
     '', 'Each definition is PROPOSED (a reading aid, not a new rule); examples are constructed INFERENCES/illustrations and are not claims of compiled runs. Definitions count whitespace-separated words. The first ten are the recommended prerequisites to the rest. No definition uses a later glossary head or ordinary plural of one; logical meaning depends on the standard mathematical vocabulary listed after the dictionary.',
     '']
# Give literal exact count dynamically rather than a fixed inaccurate header.
ret[2]='**SEALED — bounded author dictionary complete, independent review still owed.** Exactly 40 short definitions, 40 examples, and all 199 frozen sampled occurrences have individual contextual readings. No claim is made for any unsampled appearance. No compiler, source edit, native run, or owner decision.'
for i,(h,d,e) in enumerate(defs,1):
    ret+= [f'### {i}. {h}',f'**Definition ({len(d.split())} words):** {d}',f'**Example:** {e}','']
ret+= [(p/'EXTRA.md').read_text(),
       '## Tested contexts (SOURCE lines, INFERENCE judgments)',
       'The sampling rule in FREEZE.md was fixed before retrieval: case-insensitive literal full words, not plurals or stem variants; include headings, notation, and compound constituents. First, last, and ordinal quartile positions are chosen; use all if fewer than five. Counts and coordinates distinguish repeated appearances on a single line. The full exact sampled source lines and ordinals are retained in SAMPLES.json. "FIT" means the contextual sense is consistent with the short definition, not that a theorem was proved. "OTHER" means the technical definition cannot be substituted as written or its exact formal premise is not stated; distinguish a second sense instead of alleging an error. "GRAMMAR" marks ordinary grammatical usage. Each note states why.',
       '',*table,
       '## Exact exception quotations',
       'SOURCE: quotations are exact substrings of the pinned DESIGN text at the addressed occurrence; where the sample is a table cell, the quoted cell is the exact table entry. INFERENCE: interpret as distinct senses or broader ordinary usage, not established contradictions to the operative rules.',
       '']
for h,l,c,tag,q,n in qrows:
    ret += [f'### {h}, L{l}:{c} ({tag})','', '> '+q, '',f'**Reading:** {n}','']
ret+=['## Checks and limits',
      f'Executed bounded Python checks: all three input hashes; all 40 frozen heads and {sum(counts.values())} sample addresses; all {len(defs)} definitions have 1–30 words (observed maximum {max(len(d.split()) for _,d,_ in defs)}); all {len(qrows)} exception quotations contain the exact sampled occurrence. The later-head lexical control found zero forward hits across all definitions. It checks standard spellings and plurals, not every conceptual dependency; order and the plain mathematical vocabulary were additionally reviewed by hand.',
      'The root Dot independently recomputed the same forty literal-head counts, ordinal sample selection, 199 line and column addresses and exact line text via direct substring/boundary checks; all agreed. This checks address evidence, not exhaustive semantic correctness. The independent reviewer still has to sample other contexts.',
      '',
      'Commands are in COMMANDS.md, the sample generator and report builder are delivered as replayable standard-library scripts. SOURCE: no unlisted repository source or imported material was read. All output remains author evidence; no change of design standing, terminology mandate beyond this reading aid, proof or qualification is implied.',
      '',
      '']
(p/'REPORT.md').write_text('\n'.join(ret),encoding='utf-8')
(p/'COUNTS.json').write_text(json.dumps({'heads':len(heads),'samples':sum(counts.values()),'judgments':dict(counts),'max_definition_words':max(len(d.split()) for _,d,_ in defs),'exception_quotes':len(qrows),'dependencies':dep},ensure_ascii=False,indent=2)+'\n')
print('40 heads; 199 sampled occurrences;',dict(counts),'max definition words',max(len(d.split()) for _,d,_ in defs),'exact quotes',len(qrows),'no later-head literal dependency')
