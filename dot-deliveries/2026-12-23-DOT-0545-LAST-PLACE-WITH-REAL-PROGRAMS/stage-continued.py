import pathlib,json,subprocess,re
q=pathlib.Path('q0545').resolve();src=q/'stage';p=q/'inputs/cloud-deliveries/2026-12-23-edition-four-reader/patches';paths=[next(p.glob(f'{i}-*.patch')) for i in range(9,18)];p=q/'inputs/cloud-deliveries/2026-12-23-last-place-final/patches';paths +=[p/x for x in ['1-last-place.patch','2-room-in-driver.patch','3-named-calls.patch','4-kept-tests.patch','5-page-on-fourteen.patch','6-shelf.patch']];log=[]
for pt in paths:
 excl=[]
 if pt.name=='9-decisions-and-set.patch':excl=['.gitattributes']
 if pt.name=='6-shelf.patch':excl=[p for p in ('examples/README.md','examples/catalogue.json','examples/run.py') if not (src/p).exists()]
 opts=['--exclude='+a for a in excl];print('PATCH',pt.parent.parent.name,pt.name,'EXCLUDE UNBOUND',excl,flush=True)
 r=subprocess.run(['git','apply','--check',*opts,str(pt)],cwd=src,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);print(r.stdout.decode(),end='');row={'patch':pt.parent.parent.name+'/'+pt.name,'excludes':excl,'check_exit':r.returncode};log.append(row)
 if r.returncode:print('STOP SCOPED APPLICATION',flush=True);break
 r=subprocess.run(['git','apply',*opts,str(pt)],cwd=src,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);print(r.stdout.decode(),end='');row['apply_exit']=r.returncode
 if r.returncode:break
 print('APPLIED',flush=True)
(q/'delivery/PATCH-CONTINUED.json').write_text(json.dumps(log,indent=2)+'\n')
