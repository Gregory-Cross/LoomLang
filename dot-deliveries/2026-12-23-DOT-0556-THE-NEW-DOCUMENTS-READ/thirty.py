"""Independent thirty starts, fixed from E3/E4 pages before author documents."""
import json,hashlib,copy,pathlib,sys
def base(name):
 return {'batch':'dot556','start':name,'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'pool':{'x':1},'admissions':{'h':'x'},'offered':['h'],'builtin_pool':[],'grant':{'W':1000,'C':1000},'declarations':[],'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'root':'r','sites':{'r':['local','d.p']}}}},'selection':['d','r',1]}
def make(d,sites,root='r'):d['program']['definitions']['d'].update(root=root,sites=sites);return d
def prim(d,op,x,y):
 d['pool']={'x':x};lab='x' if x==y else 'y'
 if x!=y:d['pool']['y']=y
 return make(d,{'r':['prim',op,['a','b']],'a':['local','d.p'],'b':['literal',lab]})
def schedule(d,site,after,cause='test'):d['context']['schedule']={'selection':['d',site,1],'after':after,'cause':cause};return d
def raw(d):return (json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n').encode()
def rows():
 def emit(n,clause,focus,d,change=lambda b:b):
  d['start']=n;return n,clause,focus,change(raw(d))
 # 1–8 exact document boundary, distinct from grounds.
 for n,txt,change in [
 ('bom','strict UTF-8 no BOM',lambda b:b'\xef\xbb\xbf'+b),
 ('duplicate','duplicate member at depth',lambda b:b.replace(b'"W":1000',b'"W":1000,"W":1000')),
 ('leading-zero','decimal leading zero',lambda b:b.replace(b'"W":1000',b'"W":01000')),
 ('negative-zero','no sign including -0',lambda b:b.replace(b'"W":1000',b'"W":-0')),
 ('boolean','boolean not admitted',lambda b:b.replace(b'"W":1000',b'"W":true')),
 ('escape','backslash forbidden in string',lambda b:b.replace(b'"batch":"dot556"',b'"batch":"dot\\u003556"')),
 ('white-space','only CR LF space tab accepted',lambda b:b' \t\r\n'+b+b'\t\r'),
 ('extra-member','unknown schedule member',lambda b:b.replace(b'"after":"hold"',b'"after":"hold","extra":0'))]:
  d=base(n)
  if n=='extra-member':schedule(d,'r','hold')
  yield emit(n,'E4-a Text/White space/Members',txt,d,change)
 d=base('missing-W');del d['grant']['W'];yield emit('missing-W','E4-a Members; E3-d','sole configuration ground, not document refusal',d)
 d=base('two-grounds');del d['grant']['W'];del d['grant']['C'];d['selection']=['d','r',0];yield emit('two-grounds','E3-d order','multiple grounds, no entered event',d)
 d=base('dead-nullary');d['program']['definitions']['f']={'parameters':[],'root':'r','sites':{'r':['literal','x']}};d['program']['definitions']['g']={'parameters':['p'],'root':'r','sites':{'r':['call','f',[]]}};yield emit('dead-nullary','E4-a Trees/E3-a','uncalled definition with nullary call still document refusal',d)
 d=base('zero-head');d['program']['definitions']['f']={'parameters':[],'rules':[{'patterns':[],'body':'r'}],'sites':{'r':['literal','x']}};yield emit('zero-head','MEMBERS head_coverage','unused nullary ruled definition; vacuous all-variable head, explicit convention open',d)
 d=base('lexical-scope');make(d,{'r':['let','a','b'],'a':['literal','x'],'b':['local','d.r']});yield emit('lexical-scope','E3-c let','let extension supplier, then local bound at prefix',d)
 d=base('let-missing');make(d,{'r':['let','a','b'],'a':['local','d.r'],'b':['literal','x']});yield emit('let-missing','E4-a Trees','initializer cannot see let binder',d)
 d=base('add-shared');make(d,{'r':['prim','add',['a','a']],'a':['local','d.p']});d['selection']=['d','a',2];yield emit('add-shared','E4-b operands','same written primitive child paid twice, visit2 sample',d)
 for after in ('before-quote','hold','commit'):
  d=prim(base('compare-'+after),'compare',2,3);schedule(d,'r',after);yield emit('compare-'+after,'E4-e schedule; E4-b compare ranges','stop comparison '+after,d)
 d=prim(base('add-hold'),'add',1,2);schedule(d,'r','hold');yield emit('add-hold','MEMBERS primitive hold exception','natural-add route retained at hold, release full hold',d)
 d=prim(base('sub-work'),'sub',9,2);d['grant']={'W':4,'C':0};yield emit('sub-work','E4-b S/D','sized work refusal width evidence and no digits',d)
 d=prim(base('zero-shl'),'shl',0,2**1000);d['grant']={'W':1019,'C':1};yield emit('zero-shl','E4-b shl.zero','large amount, exact paired price 1016, formed zero',d)
 d=prim(base('positive-shl-cert'),'shl',1,2**1000);d['grant']={'W':6,'C':1};yield emit('positive-shl-cert','E4-b certified shift','symbolic interval endpoints, no point, classification short',d)
 d=prim(base('zero-shl-both-short'),'shl',0,0);d['grant']={'W':18,'C':0};yield emit('zero-shl-both-short','E4-b paired work priority','quote16,1 deficit1,1 work refusal',d)
 d=prim(base('div-zero'),'divmod',7,0);yield emit('div-zero','E4-c','standing zero and obtained dividend, tuple only formed',d)
 d=prim(base('div-funded'),'divmod',13,3);schedule(d,'r','commit');yield emit('div-funded','E4-c/E4-e','paid commit cut after three consecutive names, no L, retained emission',d)
 d=base('analysis-open-cut');d['pool']={'x':1};make(d,{'r':['case_of','s','option',[[0,'a'],[1,'b']],None],'s':['local','d.p'],'a':['literal','x'],'b':['literal','x']});schedule(d,'s','commit');yield emit('analysis-open-cut','E4-e/MEMBERS analysis-subject-cut','subject commit interrupted before selection, open cut',d)
 d=base('analysis-arm-cut');d['pool']={'x':1,'c':['case','option',2,1,'x']};make(d,{'r':['case_of','s','option',[[0,'a'],[1,'b']],None],'s':['literal','c'],'a':['literal','x'],'b':['local','d.r.b1']});schedule(d,'b','before-quote');yield emit('analysis-arm-cut','E4-e/MEMBERS analysis','selected branch interrupted, no open subject cut',d)
 d=base('ruled-work-cut');make(d,{'r':['call','f',['a']],'a':['local','d.p']});d['program']['definitions']['f']={'parameters':['q'],'rules':[{'patterns':[['var','v']],'body':'r'}],'sites':{'r':['local','f.r0.v']}};d['grant']['W']=2;yield emit('ruled-work-cut','MEMBERS rule-selection','call refused work, unreached rule-selection line',d)
 d=base('rule-unmatched');make(d,{'r':['call','f',['a']],'a':['local','d.p']});d['program']['definitions']['f']={'parameters':['q'],'rules':[{'patterns':[['con','option',0,[]]],'body':'r'}],'sites':{'r':['literal','x']}};yield emit('rule-unmatched','E3-c/E4-e','paid call, unmatched failure, no stop',d)
 d=base('B14-live');make(d,{'r':['prim','mul',['l','b']],'l':['let','a','s'],'a':['local','d.p'],'s':['case_of','q','option',[[0,'c'],[1,'e']],None],'q':['local','d.p'],'c':['literal','x'],'e':['literal','x'],'b':['literal','x']});yield emit('B14-live','E4-d B14','let-body hides analysis at live primitive operand, document refusal after grounds',d)
if __name__=='__main__':
 p=pathlib.Path(sys.argv[1]);p.mkdir(exist_ok=True)
 out=[]
 for n,c,f,b in rows():
  (p/(n+'.json')).write_bytes(b);out.append(dict(name=n,clause=c,focus=f,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b)))
 assert len(out)==30
 print(json.dumps(out,indent=2))
