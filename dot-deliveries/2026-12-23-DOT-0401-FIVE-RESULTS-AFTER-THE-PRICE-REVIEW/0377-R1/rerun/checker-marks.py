import pathlib,sys,json,resource,hashlib
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
P=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(P));from mark import Marks
import notation
orig=P/'rerun/originals';out=P/'rerun/corrected-checkers';out.mkdir()
for k in ('prime','shortest','groups'):
 # parse exact archive text; comments ignored. New annotations use clean inverse, not appended old comments.
 oldtext=(orig/(k+'.loom')).read_text();g,mp,_=notation.parse(oldtext,external_pool=True)
 clean=notation.inverse(g);g2,mp,_=notation.parse(clean,external_pool=True);assert g2==g
 old=json.loads((orig/(k+'.json')).read_text());m=Marks(g).run();new=m.data()
 # original names unchanged (except adding no phase to names) and path/site count now corrected.
 assert old['names']==new['names']
 count=lambda q:sum(len(r['names'])for r in q['marks']if r['phase']!='entry-live')
 x=dict(name=k,old=count(old),new=count(new),removed_false_else=0,phase_changed=0)
 def keys(q):return {(r['definition'],tuple(r['path']),r['phase']):r for r in q['marks']}
 a,b=keys(old),keys(new)
 x['removed_false_else']=sum(len(r['names'])for p,r in a.items()if p[2]=='else'and p not in b)
 # Scope starts preserved in new begin; old replaced by let marks now own phase.
 x['new_let_begin']=sum(len(r['names'])for p,r in b.items()if p[2]=='let-begin')
 x['recovered_name_ends']=x['new']-(x['old']-x['removed_false_else'])
 print(json.dumps(x,ensure_ascii=False))
 (out/(k+'.loom')).write_text(m.annotated(clean,mp));(out/(k+'.json')).write_text(json.dumps(new,separators=(',',':'),ensure_ascii=False)+'\n')
