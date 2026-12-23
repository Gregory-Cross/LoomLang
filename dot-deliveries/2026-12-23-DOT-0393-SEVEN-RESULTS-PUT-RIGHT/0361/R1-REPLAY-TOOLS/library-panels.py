"""0361 rework using bound integrated library graph, no 0332 helper source. Safe public-call tests, merge/extract controls and exact 17 guard directions."""
from common import *
D=P/'0361';sys.path.insert(0,str(D));from integrate import extract,closure
from extract import merge
L=json.load(open(D/'LIBRARY.json'));N=json.load(open(D/'NAMES.json'));defs=L['program']['definitions']
z=lambda x:Case('zrow',0,x)if x>=0 else Case('zrow',1,-x-1)
err=lambda i:Case('qout',i,());u=();T=Case('zrow',1,u);T0=Case('zrow',0,u)
def packed(x):
 if type(x)is int:return x
 if type(x)is tuple:return [packed(v)for v in x]
 if isinstance(x,Case):return {'case':[x.ch,x.j,packed(x.v)]}
 raise ValueError(x)
cache={}
def wrapper(op):
 if op not in cache:
  d=extract(L,[op],op);n=len(d['program']['definitions'][op]['parameters']);s={'root':['call',op,[]]};labels=['zero','one','two','three','four','five','six']
  for j in range(n):
   s['root'][2].append(f'g{j}');s[f'g{j}']=['get',f'p{j}',f'i{j}'];s[f'p{j}']=['local','main.input'];s[f'i{j}']=['literal',labels[j]]
  d['program']['definitions']['main']={'parameters':['input'],'root':'root','sites':s};d['program']['entry']='main';d['pool'].update(L['pool']);cache[op]=d
 return cache[op]
def start(op,args,key):
 d=wrapper(op);return doc(d['program'],args,key,L['declarations'],d['pool'],d['builtin_pool'])
def additional():
 C=lambda *a:('check',tuple(map(z,a)),0)
 a=[C(20,8,1,12),C(8,8,0,8),C(20,-8,-1,12),C(8,-8,0,8),C(-4,8,-2,12),C(-8,8,-2,8),C(-8,-8,2,8),C(-4,-8,2,12),C(-4,256,-2,252),C(5,0,1,5),C(0,0,1,0),C(-5,0,7,-5),C(-5,0,0,-4),C(-5,3,0,-5),C(5,-3,1,5),C(5,-3,1,8),C(0,-16,1,0),('check',tuple(map(z,[-5,0,0,-5])),1),('frac_read',((T0,1),),err(2)),('frac_read',((T,1),),err(2)),('frac_read',((z(1),NONE),),err(2)),('frac_read',((z(1),u),),err(2)),('frac_checkadd',((z(2),4),(z(1),3),(z(5),6),z(-1),z(1)),0),('frac_checkmul',((z(2),4),(z(1),3),(z(1),6),z(1),z(0)),0),('frac_checkmul',((z(1),2),(z(2),6),(z(1),6),z(1),z(0)),0),('frac_checkmul',((z(0),1),(z(1),3),(z(0),1),T,z(1)),0)]
 assert len(a)==26
 return [dict(key=f'added-{i:02}',op=k,args=packed(args),expected=packed(e),cohort='new')for i,(k,args,e)in enumerate(a)]
def old():
 rows=[];A={x['name']:x for x in json.load(open(D/'COMPARISONS-ARCHIVES.json'))}
 for name in ('new.jsonl','distinct.jsonl'):
  x=A[name];z=b''.join(base64.b64decode((D/f).read_bytes())for f in x['parts']);assert sha(z)==x['compressed_sha256'];b=gzip.decompress(z);assert len(b)==x['raw_bytes']and sha(b)==x['raw_sha256'];q=list(map(json.loads,b.splitlines()));assert len(q)==x['rows'];rows.extend(dict(r,cohort='old-direct')for r in q)
 rows.extend(dict(r,cohort='old-controls')for r in map(json.loads,(D/'REVIEW-CONTROLS.jsonl').open()));return rows
def test_tool():
 # Two gallery programs split into caller and closure; relabel one existing pool constant with an independent alias; add collision old label to different natural.
 result=[];Q=D/'R1-GALLERY';Q.mkdir(exist_ok=False)
 for name in ('continued','two-equations'):
  original=json.load(open(D/(name+'-START.json')));pr=original['program']['definitions'];user={k:copy.deepcopy(v)for k,v in pr.items()if defs.get(k)!=v};needed=sorted({a[1]for d in user.values()for a in d['sites'].values()if a[0]=='call'and a[1]not in user});mine=copy.deepcopy(original);mine['program']['definitions']=user
  # Force a real pool name clash while maintaining all user value references and roots by alpha-renaming old constant.
  oldlabel='two' if 'two'in mine['pool']else 'one';newlabel='owner_'+oldlabel;pool=mine['pool'];pool[newlabel]=pool.pop(oldlabel)
  for x in pool.values():
   if type(x)is list and x[0]=='tuple':x[1]=[newlabel if y==oldlabel else y for y in x[1]]
   if type(x)is list and x[0]=='case'and x[4]==oldlabel:x[4]=newlabel
  for d in user.values():
   for a in d['sites'].values():
    if a==['literal',oldlabel]:a[1]=newlabel
  mine['admissions']={k:newlabel if v==oldlabel else v for k,v in mine['admissions'].items()};mine['builtin_pool']=[newlabel if k==oldlabel else k for k in mine['builtin_pool']];pool[oldlabel]=987654321
  local=Q/(name+'-caller.json');dest=Q/(name+'-joined.json');local.write_bytes(enc(mine));
  # exact patched CLI, no hand merge; --into keeps caller entry and references by content.
  p=subprocess.run([sys.executable,'-B',str(D/'extract.py'),str(D/'LIBRARY.json'),needed[0],str(dest),*needed,'--into',str(local)],capture_output=True,timeout=4,check=True);joined=json.load(open(dest));a,_=modeled(original,timeout_s=4);b,_=modeled(joined,timeout_s=4);assert all(a[k]==b[k]for k in ('result','W','C','E'))and b['status']=='RETURN';assert joined['pool'][oldlabel]==987654321 and joined['pool'][newlabel]==original['pool'][oldlabel]
  turn=dict(name=name,needed=needed,caller_sha256=sha(local.read_bytes()),joined_sha256=sha(dest.read_bytes()),original=a,joined=b,stderr=p.stderr.decode(),labels=[oldlabel,newlabel]);result.append(turn)
  # Clash exact definition and choice; no silent override. These use the reviewed merge itself, not only the CLI output.
  part=extract(L,needed,needed[0]);bad=copy.deepcopy(mine);k=next(iter(part['program']['definitions']));bad['program']['definitions'][k]={'parameters':['wrong'],'root':'x','sites':{'x':['literal',newlabel]}}
  try:merge(bad,part);raise AssertionError('definition clash accepted')
  except ValueError as e:turn['definition_clash']=str(e)
  bad=copy.deepcopy(mine);name0,count=part['declarations'][0];bad['declarations']=[[a,b+1 if a==name0 else b]for a,b in bad['declarations']]
  if name0 not in dict(bad['declarations']):bad['declarations'].append([name0,count+1])
  try:merge(bad,part);raise AssertionError('choice clash accepted')
  except ValueError as e:turn['choice_clash']=str(e)
 (D/'R1-GALLERY-RESULTS.json').write_bytes(enc(result));return result

def model():
 rows=old()+additional();G={'check_core':['s32','s84','s108','s188','s214','s17','s88','s145','s150','s155'],'checkneg':['s64'],'frac_checkadd':['s0'],'frac_checkmul':['s0','s6','s18'],'frac_rawstatus':['s16','s22']};guardlist=[(n,s)for n,x in G.items()for s in x];assert len(guardlist)==17
 hit={};allhits=[];np=[];selected={x['key']for x in map(json.loads,(D/'NATIVE-R1.jsonl').open())}
 with (D/'R1-MODEL-REPLAY.jsonl').open('x',buffering=1)as f:
  for i,r in enumerate(rows):
   a=decode_packed(r['args']);d=start(r['op'],a,r['key']);b,m=modeled(d,trace=r['cohort']=='new',timeout_s=4,Wcap=10**7,Ecap=10**6);expected=show(decode_packed(r['expected']));ok=b['status']=='RETURN'and b['result']==expected and (r['cohort']=='new'or all(b[k]==r[k]for k in ('W','C','E')));b.update(key=r['key'],op=r['op'],cohort=r['cohort'],agreement=ok,expected=expected);f.write(enc(b).decode())
   if r['cohort']=='new':
    assert ok,(r,b)
    for n,s in guardlist:
     tags=m.reached.get((n,s),set())
     if not tags:continue
     for arm in range(3):
      if tags=={arm}:continue
      a0,_=modeled(d,(n,s,'arm',arm),timeout_s=.5)
      if a0['status']=='RETURN'and a0.get('result')!=expected:
       p=dict(guard=f'{n}:{s}',arm=arm,key=r['key'],old=expected,new=a0['result'],args=r['args'],op=r['op'],meter=[a0['W'],a0['C'],a0['E']]);hit.setdefault((n,s),p);allhits.append(p)
   if ok and (r['cohort']=='new'or r['key']in selected):np.append(dict(key=r['key'],op=r['op'],args=r['args'],expected=b,cohort=r['cohort']))
   if (i+1)%200==0:print('library model',i+1,'/',len(rows),flush=True)
 (D/'R1-ADDED-MUTATIONS.json').write_bytes(enc(dict(guard_count=17,killed=list(hit.values()),all_hits=allhits,unwitnessed=[list(k)for k in guardlist if k not in hit])))
 (D/'R1-NATIVE-PLAN.jsonl').write_bytes(b''.join(enc(r)for r in np));g=test_tool();print('library model complete',len(rows),'guard kills',len(hit),'new native gallery',len(g),flush=True)

def native_replay():
 rows=list(map(json.loads,(D/'R1-NATIVE-PLAN.jsonl').open()));f=D/'R1-NATIVE-REPLAY.jsonl';done={r['key']for r in map(json.loads,f.open())}if f.exists()else set()
 with f.open('a',buffering=1)as out:
  for i,r in enumerate(sorted(rows,key=lambda x:x['cohort']!='new')):
   if r['key']in done:continue
   d=start(r['op'],decode_packed(r['args']),r['key']);m=r['expected'];d['grant']={'W':m['W'],'C':m['C']};a=native(d);a.update(key=r['key'],cohort=r['cohort'],match=a['status']=='RETURN'and all(a[k]==m[k]for k in ('result','W','C','E')));out.write(enc(a).decode())
  for r in map(json.loads,(D/'PROGRAMS-MODEL.jsonl').open()):
   n=r['key'];d=json.load(open(D/(n+'-START.json')));m,_=modeled(d);a=native(d);a.update(key=n,cohort='old-gallery',match=a['status']=='RETURN'and all(a[k]==m[k]for k in ('result','W','C','E')));out.write(enc(a).decode())
  ex=json.load(open(D/'EXAMPLE-START.json'));m,_=modeled(ex);assert (m['W'],m['C'],m['E'],m['result'])==(162,13,36,'zrow.0(5)');a=native(ex);a.update(key='example-add',cohort='old-gallery',match=a['status']=='RETURN'and all(a[k]==m[k]for k in ('result','W','C','E')));out.write(enc(a).decode())
  for r in json.load(open(D/'R1-GALLERY-RESULTS.json')):
   n=r['name'];d=json.load(open(D/'R1-GALLERY'/(n+'-joined.json')));m=r['joined'];a=native(d);a.update(key=n+'-joined',cohort='new-gallery',match=a['status']=='RETURN'and all(a[k]==m[k]for k in ('result','W','C','E')));out.write(enc(a).decode())
 print('library native complete',flush=True)
if __name__=='__main__':model()if sys.argv[1]=='model'else native_replay()
