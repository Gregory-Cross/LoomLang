import json,pathlib
ROOT=pathlib.Path(__file__).resolve().parent
D=ROOT/'documents'; D.mkdir(exist_ok=True)
def plain(params,sites,root):
 return {'parameters':params,'sites':sites,'root':root}
def ruledef(params,sites,rules):
 return {'parameters':params,'sites':sites,'rules':rules}
def save(name,defs,result,profile='a3b-pair',entry='main',offered='input',choices={},pool={},why=''):
 data={'batch':'names648','start':name,'context':{'admission':'a','admission_map':'map','build':'b','descriptors':{'canonical':'K0','hash':'H0','profile':profile},'export':'b','program':'p','schedule':'no-external-interruption','scope':'serial-root'},'pool':{'zero':0,'one':1,'two':2,'input':7,**pool},'admissions':{'offer':offered},'offered':['offer'],'builtin_pool':[],'grant':{'W':100000,'C':100000},'declarations':choices,'program':{'entry':entry,'definitions':defs},'selection':[entry,'entry',1]}
 (D/(name+'.json')).write_text(json.dumps(data,separators=(',',':'),ensure_ascii=False)+'\n')
 expected[name]={'result':result,'reason':why,'profile':profile}
expected={}
# Ten base cases, each E3 and E4. Explicit name meanings derived by reading the page.
for p,suf in [('a3b-pair','3'),('a4-pair','4')]:
 def item(base,defs,result,why,**kw):save(base+suf,defs,result,profile=p,why=why,**kw)
 item('01-forward-',{'main':plain(['x'],{'r':['call','later',['a']],'a':['local','main.x']},'r'),'later':plain(['v'],{'r':['local','later.v']},'r')},7,'call index 1, local main.x=0; callee v=0')
 item('02-earlier-',{'earlier':plain(['v'],{'r':['local','earlier.v']},'r'),'main':plain(['x'],{'r':['call','earlier',['a']],'a':['local','main.x']},'r')},7,'entry index 1; call index 0; both local 0')
 item('03-two-scopes-',{'main':plain(['x'],{'r':['let','i','b'],'i':['literal','two'],'b':['let','j','s'],'j':['local','main.r'],'s':['prim','add',['u','v']],'u':['local','main.b'],'v':['local','main.x']},'r')},9,'j sees r=0; inside b body b=0, r=1, x=2')
 item('04-name-kinds-',{'main':plain(['other'],{'r':['call','other',['a']],'a':['local','main.other']},'r'),'other':plain(['main'],{'r':['local','other.main']},'r')},7,'definition other index 1, parameter other position 0, no cross namespace')
 item('05-let-init-',{'main':plain(['x'],{'r':['let','i','b'],'i':['local','main.x'],'b':['prim','sub',['u','v']],'u':['local','main.r'],'v':['literal','two']},'r')},5,'initializer x=0; body r=0, x=1')
 item('06-two-params-',{'main':plain(['x'],{'r':['call','pair-sub',['u','v']],'u':['local','main.x'],'v':['literal','two']},'r'),'pair-sub':plain(['right','left'],{'r':['prim','sub',['u','v']],'u':['local','pair-sub.right'],'v':['local','pair-sub.left']},'r')},5,'callee parameter order right position 0 (7), left 1 (2)')
 item('07-shared-prim-',{'main':plain(['x'],{'r':['prim','add',['a','a']],'a':['local','main.x']},'r')},14,'one written site a, twice same local position 0')
 item('08-branch-',{'main':plain(['x'],{'s':['case_of','subject','wrap',[[0,'b']],'z'],'subject':['case','wrap',0,'payload'],'payload':['literal','two'],'b':['prim','add',['u','v']],'u':['local','main.s.b0'],'v':['local','main.x'],'z':['literal','one']},'s')},9,'arm payload position 0 (2), x=1 (7); subject/else outer scope',choices={'wrap':2})
 item('09-ruled-',{'main':plain(['x'],{'r':['call','f',['a','b']],'a':['literal','boxed'],'b':['local','main.x']},'r'),'f':ruledef(['p','q'],{'r':['prim','add',['left','right']],'left':['local','f.r0.z'],'right':['local','f.r0.w']},[{'patterns':[['con','wrap',0,[['var','z']]],['var','w']],'body':'r'}])},9,'rule z from first payload position 0; w from second argument position 1; no p/q scope',choices={'wrap':1},pool={'boxed':['case','wrap',1,0,'two']})
 item('10-nested-branch-rule-',{'main':plain(['x'],{'r':['call','f',['a']],'a':['local','main.x']},'r'),'f':ruledef(['p'],{'r0':['case_of','subject','wrap',[[0,'b']],'else'],'subject':['case','wrap',0,'payload'],'payload':['literal','two'],'b':['prim','add',['u','v']],'u':['local','f.r0.b0'],'v':['local','f.r0.x'],'else':['local','f.r0.x']},[{'patterns':[['var','x']],'body':'r0'}])},9,'rule x index 0 in subject/else; branch b0 index 0 and x index 1 in arm',choices={'wrap':1})
(ROOT/'EXPECTED.json').write_text(json.dumps(expected,indent=2)+'\n')
