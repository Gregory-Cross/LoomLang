"""Build frozen minimal starts; no evaluation."""
import json, copy, pathlib
OUT=pathlib.Path(__file__).parent
P=['b2-pair','b3-pair','b4-pair','b8-pair','b11-pair','b13-pair','a1-add-pair','a2-tuple-pair','a2-pair','a3a-pair','a3b-pair']
ROWS=[{'entry','local','literal'},{'entry','local','literal','call','let'},{'entry','local','literal','call','let','tuple','case','analysis'},{'entry','local','literal','let','tuple','case','analysis','divmod','compare'},{'entry','local','literal','tuple','case','add','get','length'},{'entry','local','literal','call','let','sub'},{'entry','local','literal','call','let','add','sub'},{'entry','local','literal','call','let','tuple'},{'entry','local','literal','call','let','tuple','add','sub','get','length'},{'entry','local','literal','call','let','tuple','case','add','sub','compare','get','length'},{'entry','local','literal','call','let','tuple','case','add','sub','compare','get','length','analysis','rule-selection'}]
rows=dict(zip(P,ROWS))
out=[]
def plain(p,tag):
 d={'batch':'PANEL','start':p+'-'+tag,'context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':p},'export':'b','program':'P0','schedule':'no-external-interruption','scope':'serial-root'},'pool':{'n':2},'admissions':{'h':'n'},'offered':['h'],'grant':{'W':1000,'C':1000},'declarations':{},'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'root':'r','sites':{'r':['local','d.p']}}}},'selection':['d','r',1]}
 if p.startswith('a3'): d['builtin_pool']=[]
 if p in ('b8-pair','b11-pair','b4-pair'): d['admission_mode']='program-choice-roots'
 if p=='b8-pair':
  d['builtin_pool']=['empty','none'];d['pool'].update(empty=['tuple',[]],none=['case','option',2,0,'empty'])
 if p in ('b8-pair','b13-pair','a1-add-pair'):d['fixture_key']='PANEL/'+d['start']+'@synthetic'
 if p in ('b13-pair','a1-add-pair'): d['reading']='metered'
 return d
def add(d,expect,value=None,why='',debit=None):
 out.append({'id':d['start'],'profile':d['context']['descriptors']['profile'],'expect':expect,'value':value,'debit':debit,'why':why,'start':d})
def set_sites(d,s,root='r'):
 a=d['program']['definitions']['d']; a['sites']=s;a['root']=root;d['selection']=['d',root,1]
for p in P:
 for tag in ['local','literal','zero','missing-W','unknown-selection','call','let','tuple','case','analysis','rule','add','sub','compare','divmod','get','length','wrong-kind-length','case-catalogue','extra-mode','stop-hold']:
  d=plain(p,tag); s=d['program']['definitions']['d']['sites']; expect='return'; val='2'; debit=None; why=''
  e3=p.startswith('a3'); tuplep=p.startswith('a2'); fueled=p in ('b13-pair','a1-add-pair'); b8=p=='b8-pair'; b11=p=='b11-pair'
  a=rows[p]
  if tag=='local':debit=[2,0]
  elif tag=='literal': s['r']=['literal','n'];debit=[2,0]
  elif tag=='zero':d['grant']['W']=0;expect='stop';val=None
  elif tag=='missing-W':del d['grant']['W'];expect='refusal';val=None
  elif tag=='unknown-selection':d['selection']=['d','unknown',1];expect='observer-split'
  elif tag=='call':
   set_sites(d,{'x':['local','d.p'],'r':['call','f',['x']]});d['program']['definitions']['f']={'parameters':['p'],'root':'s','sites':{'s':['local','f.p']}}
   if tag not in a:expect='refusal'
   else:debit=[4,0]
  elif tag=='let':
   set_sites(d,{'x':['local','d.p'],'r':['let','x','y'],'y':['local','d.r']});debit=[3,0]
   if tag not in a:expect='refusal'
  elif tag=='tuple':
   set_sites(d,{'r':['tuple',[]]});val='⟨⟩';debit=[2,1]
   if tag not in a:expect='tool' if fueled else 'refusal'
  elif tag=='case':
   # B11 case requires empty tuple; other legacy unsupported profile uses local payload.
   if b11:set_sites(d,{'x':['tuple',[]],'r':['case','option',0,'x']});val='option.0(⟨⟩)';debit=[5,3]
   else:set_sites(d,{'x':['local','d.p'],'r':['case','option',1,'x']});val='option.1(2)';debit=[6,2]
   if tag not in a:expect='tool' if fueled else 'refusal'
  elif tag=='analysis':
   set_sites(d,{'x':['local','d.p'],'r':['case_of','x','option',[[0,'y'],[1,'z']],None],'y':['local','d.r.b0'],'z':['local','d.r.b1']});val='option.0(⟨⟩)'
   expect='return' if p in ('b4-pair','b8-pair','a3b-pair') else ('refusal' if p=='a3a-pair' or b11 else 'tool')
  elif tag=='rule':
   set_sites(d,{'x':['local','d.p'],'r':['call','f',['x']]})
   d['program']['definitions']['f']={'parameters':['p'],'rules':[{'patterns':[['var','x']],'body':'s'}],'sites':{'s':['local','f.r0.x']}}
   if p=='b4-pair':d['rule_mode']='guard-free-first-match';expect='return'
   expect='return' if p in ('a3b-pair','b4-pair') else ('refusal' if p=='a3a-pair' else 'tool')
  elif tag in ('add','sub','compare','divmod'):
   d['pool']['one']=1
   op=['prim',tag,['x','y']] if (e3 or b8 or fueled) else [tag,'x','y']
   set_sites(d,{'x':['local','d.p'],'y':['literal','one'],'r':op})
   val={'add':'3','sub':'1','compare':'order.2(⟨⟩)','divmod':'⟨2,0⟩'}[tag]
   if tag not in a:
    expect='refusal' if (tuplep and tag in ('add','sub') or fueled and tag=='add') else 'tool'
  elif tag in ('get','length','wrong-kind-length'):
   op='length' if tag=='wrong-kind-length' else tag
   if tag=='wrong-kind-length' or 'tuple' not in a:
    set_sites(d,{'x':['local','d.p'],'r':[op,'x']+(['y'] if op=='get' else [])})
    if op=='get':d['pool']['zero']=0;d['program']['definitions']['d']['sites']['y']=['literal','zero']
    val='option.0(⟨⟩)'
   else:
    set_sites(d,{'x':['tuple',[]],'r':[op,'x']+(['y'] if op=='get' else [])})
    if op=='get':d['pool']['zero']=0;d['program']['definitions']['d']['sites']['y']=['literal','zero']
    val='0' if op=='length' else 'option.0(⟨⟩)'
   if op not in a:expect='refusal' if tuplep else 'tool'
  elif tag=='case-catalogue':
   d['pool'].update(empty=['tuple',[]],none=['case','option',2,0,'empty']);d['admissions']['h']='none';val='option.0(⟨⟩)'
   if p not in ('b4-pair','b8-pair','a3a-pair','a3b-pair'):expect='tool'
  elif tag=='extra-mode':
   if b11:del d['admission_mode'];expect='tool'
   elif p in ('b4-pair','b8-pair'):del d['admission_mode'];expect='tool' if b8 else 'return'
   else:d['admission_mode']='program-choice-roots';expect='tool'
  elif tag=='stop-hold':
   d['context']['schedule']={'selection':['d','entry',1],'after':'hold','cause':'panel'}
   expect='stop' if b8 or e3 else 'tool';val=None
  add(d,expect,val if expect in ('return','observer-split') else None,'SOURCE program.ml 387–399; PROGRAM-INPUT sections per profile; INFERENCE bounded row/shape prediction',debit if expect=='return' else None)
# deltas specific to profile and route
for p in P:
 for shape in ('bare','builtin','metered'):
  d=plain(p,'route-'+shape)
  for k in ('builtin_pool','reading','fixture_key','admission_mode'):d.pop(k,None)
  d['pool']={'n':2}
  if shape=='builtin':
   d['builtin_pool']=[];d['fixture_key']='PANEL/'+d['start']+'@synthetic'
  elif shape=='metered':
   d['reading']='metered';d['fixture_key']='PANEL/'+d['start']+'@synthetic'
  expect='return' if (shape=='bare' and p in ('b2-pair','b3-pair','b4-pair','a2-pair','a2-tuple-pair') or shape=='metered' and p in ('b13-pair','a1-add-pair')) else 'tool' if (p.startswith('a2') or p.startswith('a3') or p=='b11-pair' or shape=='bare') else 'refusal'
  add(d,expect,'2' if expect=='return' else None,'SOURCE program.ml 694–736,1355–1422,2890–2929')
# Genuine E3 plain compiled candidates use same documents, no separate modified wire.
d=plain('unknown-pair','local');add(d,'refusal',why='program.ml 2304 unknown-profile')
# Counted loop readings from source, one zero turn and one live turn
for p in ('b13-pair','a1-add-pair'):
 for reading in ('A','B','metered'):
  for n in (0,1):
   d=plain(p,'loop-'+reading+str(n));d['reading']=reading;d['pool']['bound']=n
   set_sites(d,{'x':['literal','bound'],'y':['local','d.p'],'z':['local','d.r.y'],'r':['for','x','y','z']})
   add(d,'tool' if p=='a1-add-pair' or reading=='metered' else 'refusal' if reading=='B' else 'return' if n==0 else 'boundary','2' if p=='b13-pair' and reading=='A' and n==0 else None,'PROGRAM-INPUT B13 readings A/B')
for i in range(0,len(out),40):
 (OUT/f'STARTS-{i//40:02}.json').write_text(json.dumps(out[i:i+40],ensure_ascii=False,indent=1)+'\n')
print(len(out))
