import pathlib,json,copy
P=pathlib.Path(__file__).parent
rows=[r for p in sorted(P.glob('STARTS-*.json')) for r in json.loads(p.read_text())]
out=[]
def new(src,id,expect,value=None,debit=None):
 r=copy.deepcopy(next(x for x in rows if x['id']==src));d=r['start'];r.update(id=id,expect=expect,value=value,debit=debit);d['start']=id
 if 'fixture_key' in d:d['fixture_key']='PANEL/'+id+'@synthetic'
 r['why']='SOURCE PI 167–173 guard controls, 179 B8 binary, 93 A2 input, INFERENCE known profile rows.'
 out.append(r);return d
for tag in ('evidence','unknown','test'):
 d=new('b4-pair-call','b4-guard-'+tag,'refusal' if tag=='unknown' else 'return','2' if tag!='unknown' else None,[4,0] if tag=='evidence' else None)
 d['rule_mode']='guard-free-first-match';d['guard_mode']='supplied-membership';d['result_maps']={}
 defs=d['program']['definitions']
 for f in defs.values():f['conditions']=[]
 defs['d']['sites']['r'].append({} if tag=='evidence' else {'0':None if tag=='unknown' else 'test'})
 if tag=='test':
  defs['test']={'parameters':['p'],'root':'yes','sites':{'empty':['tuple',[]],'yes':['case','truth',1,'empty']},'conditions':[]}
for p in ('a2-tuple-pair','a2-pair','a3a-pair','a3b-pair'):
 d=new(p+'-local',p+'-compound-root','return','⟨2⟩',[2,0])
 d['pool']['tuple']=['tuple',['n']];d['admissions']['h']='tuple'
for p in ('a2-pair','a3a-pair','a3b-pair'):
 d=new(p+'-get',p+'-get-valid','return','2')
 d['pool']['tuple']=['tuple',['n']];d['program']['definitions']['d']['sites']['x']=['literal','tuple']
d=new('b8-pair-local','b8-binary-local','return','2',[2,0]);d['pool']['n']=['natural',2,'01']
d=new('b2-pair-local','sub-pair-as-program','refusal');d['context']['descriptors']['profile']='sub-pair';out[-1]['profile']='sub-pair'
# Tiny profile routes for explicit rule/guard modes outside B4
d=new('a3b-pair-local','a3b-explicit-rule-mode','tool');d['rule_mode']='guard-free-first-match'
d=new('b3-pair-local','b3-explicit-rule-mode','tool');d['rule_mode']='guard-free-first-match'
(P/'MODE-00.json').write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n')
print(len(out))
