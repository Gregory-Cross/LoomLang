"""Render candidate appendix; operational source rules and empirical nested signature table kept distinct."""
import pathlib,json,collections,re,sys
D=pathlib.Path(sys.argv[1]);C=collections.defaultdict(set);group=collections.defaultdict(list)
for f in sorted((D/'table').glob('shapes-*.json')):
 d=json.loads(f.read_text());root=d['root'].split('=',1)[1]
 for p,s in d['shapes'].items():
  sig=json.dumps(s,sort_keys=True,separators=(',',':'))
  group[(p,sig)].append(root)
  for k,x in s.get('keys',{}).items():C[k].update(x['fixed'])
rows=['# Fixed words','Existing source assignments, observed contexts (not arbitrary user strings). Full contextual restrictions in table/shapes files.','|Field|Words|','|---|---|']
C['category'].add('configuration');C['classification'].update(['short','undetermined']);C['kind'].update(['interval','else','export','selection','handle','declaration','input','literal','builtin','constructor','occurrence']);C['operation'].add('analysis')
G=json.loads((D/'table/CORE-RULES.json').read_text())['grounds'];C['cause'].update(G);C['detail'].update(G)
for k,v in sorted(C.items()):
 if v:rows.append('|'+k+'|'+', '.join(sorted(v))+'|')
rows+=['|head_coverage values|all-variable-head, coverage-unestablished|','|possible_effects entries|unmatched-call (or empty array)|','|reference tags|canonical,natural-zero; formed; builtin,empty-tuple; builtin,none|','|observer|ordinary, linked-exact|','|profiles|a3a-pair, a3b-pair|']
(D/'FIXED-WORDS.md').write_text('\n'.join(rows)+'\n')
rows=['# Nested shape signatures (source crosswalk and old right-record calibration)','Path after $; * is ordered array element. Root column selects record family/event. Discriminant after | selects written literal discriminator. The type codes are n natural, s string, a array, o object, b bool, 0 null. Required alternatives are exact key sets for observed nested objects; source-defined variants in RECORDS.md and TABLE-AMENDMENT.md take precedence. No implication that unobserved combinations are impossible. Each name maps to exact source-token locations in FIELD-LOCI.json. Dynamic map keys are data, not fixed protocol field names.','|Context(s)|Path/discriminant|Variants of key sets|Types by key|','|---|---|---|---|']
t={'natural':'n','string':'s','array':'a','object':'o','bool':'b','null':'0','number':'#','other':'?'}
for (p,sig),roots in sorted(group.items()):
 s=json.loads(sig)
 if 'dynamic_map'in s:vs='dynamic map';types='values '+ '/'.join(s['value_types'])
 else:
  vs=' ; '.join(','.join(a) for a in s.get('variants',[]));types=' '.join(k+':'+''.join(t.get(x,x) for x in a['types']) for k,a in sorted(s.get('keys',{}).items()))
 rows.append('|'+','.join(roots).replace('private-event:','E:').replace('private-structure:','S:')+'|'+p.replace('|',' / ')+'|'+vs+'|'+types+'|')
(D/'NESTED-TABLE.md').write_text('\n'.join(rows)+'\n')
print(len(group), (D/'NESTED-TABLE.md').stat().st_size)
