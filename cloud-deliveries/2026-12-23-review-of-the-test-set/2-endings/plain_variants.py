# plain_variants.py ANSWERS DOCS OUTDIR : for each document error the compiler side could not run for its rules, the same error beside a plain f
import json,sys,os
os.makedirs(sys.argv[3],exist_ok=True)
for r in map(json.loads,open(sys.argv[1])):
    if r.get('not_run')!='rules': continue
    d=json.loads(open(os.path.join(sys.argv[2],r['name']+'.json')).read())
    if 'f' in d['program']['definitions'] and r['name'].startswith('doc.'):
        d['program']['definitions']['f']={'parameters':['q'],'root':'b1','sites':{'b1':['local','f.q']}}
        open(os.path.join(sys.argv[3],r['name']+'.json'),'w').write(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
    else: print('rules needed:',r['name'])
