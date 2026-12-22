from pathlib import Path
import re
root=Path('inputs')
D={140:'strict call example (decided)',285:'meaning/run agreement illustration (mixed proposed/decided/open)',649:'loop-code tracking relation OPEN',1491:'block lowering PROPOSED (paragraph standing)',1497:'tail-call eligibility PROPOSED; excludes counted loops',1609:'positive events and finite free work PROPOSED',1865:'counted loop core DECIDED; other clauses mixed',1869:'judgment parameterized, price open PROPOSED',1885:'meter propagation PROPOSED; primitive decisions separate',1889:'bound then seed DECIDED with P-For',1891:'P-For DECIDED (following tag)',1893:'index order DECIDED',1895:'paired positive turn construction PROPOSED; numeric work OPEN',1903:'flat scalar fee PROPOSED; exact loop-turn charge left to specification DECIDED',1954:'default loop DECIDED, smaller recursive alternative OPEN',1971:'private counter versus constructed index PROPOSED',2071:'zero bound DECIDED',2072:'nonnatural result DECIDED',2075:'none identity DECIDED; bound/seed order on wrong kind PROPOSED',2077:'general paired none/edge pricing PROPOSED (not Q0 override)',2144:'deferred replay schedule account PROPOSED',2170:'recovery/restored loop state deferred/proposed',2543:'maker provenance PROPOSED; outside unrestricted fragment',2835:'OPEN work invoice and safe advance bound',2839:'OPEN recursion replacement',2946:'future test, not loop rule',1825:'future test OPEN'}
other={'reference/ocaml/PROGRAM-INPUT.md':{68:'SOURCE reader/form restriction; not loop semantics',73:'SOURCE unmatched-call protection; loop-operand failure propagation not yet specified',178:'SOURCE historical transport/profile boundary',180:'SOURCE historical forms table',181:'SOURCE historical forms table',182:'SOURCE historical forms table',183:'SOURCE historical forms table',184:'SOURCE loop node: bound then seed, bind index and accumulator',184:'SOURCE historical forms table',188:'SOURCE A/B unpriced reading, not installed paid turn',191:'SOURCE historical hook restriction',193:'SOURCE E1 loop-free',199:'SOURCE A: conditional boundary, no projection',201:'SOURCE B: pre-entry missing row'},'compiler/m2/editions/E3/EDITION.md':{11:'SOURCE E3 offer exclusions: rejects loop; trial extension NOT installed',116:'PROPOSED record envelope; linked sample vs final balance'},'docs/spec/evaluator/ANALYSIS.md':{33:'PROPOSED R23 scope',94:'PROPOSED R23 quoted'}}
o=Path('delivery/SOURCE-LEDGER.md')
with o.open('w') as f:
 f.write('# Source sentence ledger (SOURCE excerpts with standing)\n\n')
 f.write('Current pin and 0221 predecessor in INPUT_BINDINGS. Context lines retained verbatim to avoid stripping paragraph tags. Entire LOOP and CASES-LOOP are reproduced with line anchors (including fixtures), since their statements are jointly relevant. Keyword candidates outside the selected list are enumerated separately as non-operative or incidental; general companions are included at rules referenced by the proposal. TURN.md, RECORD-CONTRACT and other links absent from 14 inputs not accessed.\n\n')
 for path,lines in [('docs/design/DESIGN.md',D),*other.items()]:
  data=(root/path).read_text().splitlines()
  f.write('## '+path+'\n\n')
  for k,s in sorted(lines.items()):
   f.write(f'- L{k} ({s}):\n\n    {data[k-1]}\n\n')
 for path in ['docs/spec/evaluator/LOOP.md','docs/spec/evaluator/CASES-LOOP.md']:
  f.write('## '+path+'\n\n')
  for i,s in enumerate((root/path).read_text().splitlines(),1):
   if not s.strip():continue
   standing='SOURCE fixture/notation' if path.endswith('CASES-LOOP.md') and i<=94 else 'SOURCE trial rule; paragraph standing as written'
   if path.endswith('/LOOP.md'):
    standing='SOURCE / INFERENCE' if s.startswith('**INFERENCE') else 'SOURCE: trial proposed except expressly decided portions'
   f.write(f'- L{i} ({standing}): {s}\n\n')
 f.write('## Remaining keyword candidates\n\n')
 for p in root.rglob('*.md'):
  path=str(p.relative_to(root))
  if path.endswith('/LOOP.md') or path.endswith('/CASES-LOOP.md'):continue
  covered=D if path.endswith('DESIGN.md') else other.get(path,{})
  for i,s in enumerate(p.read_text().splitlines(),1):
   if i not in covered and re.search(r'\b(loop(?:s|ing)?|counted[- ]loop|iteration(?:s)?|P-For|turn(?:s)?|accumulator(?:s)?)\b|\["for"',s,re.I):
    f.write(f'- {path} L{i}: {s}\n\n')
