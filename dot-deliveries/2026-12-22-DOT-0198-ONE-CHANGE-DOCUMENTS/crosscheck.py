from pathlib import Path
import runpy, json, copy
read=runpy.run_path('q0198/delivery/reader_frozen.py')['read']
d=Path('q0198/delivery/bases')
i=Path('q0198/inputs/compiler/m2/editions/E3/mixed')
R='RIGHT_START'; F='REFUSAL'
def enc(x):return json.dumps(x,separators=(',',':')).encode()
tests=[]
def add(n,base,fn,expect):
 f=(d/(base+'.json')) if (d/(base+'.json')).exists() else (i/(base+'.json'))
 x=json.loads(f.read_bytes()); fn(x)
 tests.append((n,enc(x),expect))
def sites(x):return x['program']['definitions']['d']['sites']
def f(x):return x['program']['definitions']['f']
add('missing-context','MixB',lambda x:x.pop('context'),(F,F))
add('extra-context','MixB',lambda x:x['context'].update(extra='label'),(F,F))
add('extra-descriptor','MixB',lambda x:x['context']['descriptors'].update(extra='label'),(F,F))
add('missing-W','MixB',lambda x:x['grant'].pop('W'),(1,1))
add('missing-C','MixB',lambda x:x['grant'].pop('C'),(1,1))
add('missing-both','MixB',lambda x:x.update(grant={}),(1,1))
add('missing-grant-object','MixB',lambda x:x.pop('grant'),(F,F))
add('zero-W','MixB',lambda x:x['grant'].update(W=0),(R,R))
add('text-W','MixB',lambda x:x['grant'].update(W='43'),(F,F))
add('bool-W','MixB',lambda x:x['grant'].update(W=True),(F,F))
add('null-C','MixB',lambda x:x['grant'].update(C=None),(F,F))
add('extra-W','MixB',lambda x:x['grant'].update(unknown=0),(F,F))
add('missing-admissions-key','MixB',lambda x:x['admissions'].pop('h0'),(1,1))
add('dangling-admission','MixB',lambda x:x['admissions'].update(h0='missing'),(F,F))
add('unknown-selected-zero','MixB',lambda x:x.update(selection=['d','unknown',0]),(R,2))
add('structural-selected','MixB',lambda x:x.update(selection=['d','n0',1]),(R,1))
add('non-top-entry-selected','MixB',lambda x:x.update(selection=['f','entry',1]),(R,1))
add('wrong-selection-shape','MixB',lambda x:x.update(selection=['d','n0']), (F,F))
add('schedule-structural','MixB',lambda x:x['context'].update(schedule={'selection':['d','n0',1],'after':'hold','cause':'desk'}),(F,F))
add('schedule-known-huge-visit','MixB',lambda x:x['context'].update(schedule={'selection':['d','n3',10**80],'after':'hold','cause':'desk'}),(R,R))
add('schedule-phase','SelectorShapes',lambda x:x['context']['schedule'].update(after='later'),(F,F))
add('schedule-missing-cause','SelectorShapes',lambda x:x['context']['schedule'].pop('cause'),(F,F))
add('schedule-extra','SelectorShapes',lambda x:x['context']['schedule'].update(label='extra'),(F,F))
add('declaration-removed','MixB',lambda x:x.update(declarations=[]),(2,2))
add('declared-count1','MixB',lambda x:x['declarations'][0].__setitem__(1,1),(2,2))
add('duplicate-a','MixB',lambda x:x['declarations'].append(['a',2]),(1,1))
add('redeclare-option','MixB',lambda x:x['declarations'].append(['option',2]),(1,1))
add('repeat-redeclare-option','MixB',lambda x:x['declarations'].extend([['option',2],['option',2]]),(3,3))
add('case-stored-count1','MixB',lambda x:x['pool']['x'].__setitem__(2,1),(2,2))
add('case-ordinal2','MixB',lambda x:x['pool']['x'].__setitem__(3,2),(1,1))
add('unknown-offroot-case','MixB',lambda x:x['pool'].update(u=['case','unknown',1,3,'v7']),(R,R))
add('duplicate-content-offroot','MixB',lambda x:x['pool'].update(u=7),(F,F))
add('invalid-offroot-reference','MixB',lambda x:x['pool'].update(u=['tuple',['missing']]),(F,F))
add('invalid-binary-width','SelectorShapes',lambda x:x['pool']['v4'].__setitem__(1,3),(F,F))
add('duplicate-branch-coverage','RuleShapes',lambda x:sites(x)['n0'][3][0].__setitem__(0,1),(2,2))
add('range-branch-coverage','RuleShapes',lambda x:sites(x)['n0'][3][0].__setitem__(0,2),(2,2))
add('extra-duplicate-var','RuleShapes',lambda x:f(x)['rules'][0]['patterns'].append(['var','y']),(2,2))
add('empty-rule-def','RuleShapes',lambda x:f(x).update(rules=[],sites={}),(1,1))
add('a3a-no-analysis-no-rules','RuleShapes',lambda x:x['context']['descriptors'].update(profile='a3a-pair'),(2,2))
add('unread-duplicate-parameter','RuleShapes',lambda x:f(x).update(parameters=['p','p']),(F,F))
add('B14-direct','Direct',lambda x:None,(F,F))
add('B14-direct-missing-W','Direct',lambda x:x['grant'].pop('W'),(1,1))
add('B14-through-let','ThroughLet',lambda x:None,(F,F))
# Source-level grammar tests on ordinary JSON form, no native/compiler execution.
raw=(d/'MixB.json').read_bytes()
tests.extend([('duplicate-batch', raw.replace(b'"batch":"E3"', b'"batch":"E3","batch":"E3"'),(F,F)),
              ('canonical-natural-only',raw.replace(b'"W":43',b'"W":043'),(F,F)),
              ('escape-forbidden',raw.replace(b'"batch":"E3"',b'"batch":"E\\u0033"'),(F,F))])
assert all(t[1] for t in tests)
npass=0
for name,raw,ex in tests:
 got=[]
 for obs in ('ordinary','linked-exact'):
  r=read(raw,obs)
  got.append(r.get('count') if r['status']=='PRE_ENTRY' else r['status'])
 if tuple(got)!=ex:print('DIFFERENCE',name,ex,got)
 else:npass+=1
print('INDEPENDENT DESK CONTROLS',npass,len(tests),'observer classifications',2*len(tests))
