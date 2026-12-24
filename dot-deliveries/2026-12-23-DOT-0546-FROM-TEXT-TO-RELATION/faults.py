import pathlib,re,sys,hashlib,json
import read_text as rt
root=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2])
bases=[root/'review-texts'/f'text-{i:02}.c' for i in (0,2,4,6,8)]
bases+=[next(root.glob('inputs/dot-deliveries/*0302*/compiler/program.c'))]
def mutate(t,k):
    if k==0:return t.replace('#include "a1.h"','#include "a2.h"',1)
    if k==1:return '/* injected comment */\n'+t
    if k==2:return '@'+t
    if k==3:
        m=re.search(r'(?m)^ticket loom_a1_tickets.*?;$',t);return t[:m.end()]+'\n'+m[0]+t[m.end():]
    if k==4:return t.replace(',ENTRY,',',LITERAL,',1)
    if k==5:
        m=re.search(r'(?m)^(if\(!a1_step\(r,&f,\d+\)\) goto stop;\n)(if\(!a1_step\(r,&f,\d+\)\) goto stop;\n)',t)
        if m:return t[:m.start()]+m[2]+m[1]+t[m.end():]
        m=re.search(r'(?m)^if\(!a1_step\(r,&f,0\)\) goto stop;$',t);return t[:m.end()]+'\n'+m[0]+t[m.end():]
    if k==6:return t.replace(',false)) return',',true)) return',1)
    if k==7:return t.replace('goto stop;','goto body;',1)
    if k==8:
        m=re.search(r'(?m)^if\(!a1_project\(r\)\).*$',t);return t[:m.start()]+'(void)0;'+t[m.end():]
    if k==9:
        m=re.search(r'(?m)(^static const image \w+=\{")([0-9a-f]{64})',t)
        return t[:m.start(2)]+('0' if m[2][0]!='0' else '1')+t[m.start(2)+1:]
def judge(t):
    try:rt.parse(t);return 'ACCEPT',''
    except Exception as e:return 'OUTSIDE',str(e)
h=lambda t:hashlib.sha256(t.encode()).hexdigest()
rows=[]
for i,p in enumerate(bases):
    t=p.read_text();base=judge(t)
    for k in range(10):
        try:z=mutate(t,k);assert z!=t
        except Exception as e:rows.append(dict(base=i,kind=k,status='NOT RUN',reason=type(e).__name__));continue
        verdict=judge(z)
        rows.append(dict(base=i,kind=k,base_sha=h(t),mutant_sha=h(z),healthy=base,mutant=verdict,classification='unscorable: base OUTSIDE'))
(out/'faults.json').write_text(json.dumps(rows,indent=2)+'\n')
print('mutants',sum('mutant' in r for r in rows),'unique',len({r['mutant_sha'] for r in rows if 'mutant_sha' in r}),'base outside',sum('healthy'in r and r['healthy'][0]=='OUTSIDE' for r in rows),'mutant outside',sum('mutant'in r and r['mutant'][0]=='OUTSIDE' for r in rows))
