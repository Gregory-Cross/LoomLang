"""Run every guard-removed program over the adversary bank; per mutant: accepted against the specification, false claims, smallest of each."""
import json,subprocess,sys
from lib import B
# usage: mutbank.py p | x   (x uses every accepted line and every 8th other line of its bank, and skips the unreachable order.2 arms)
w0=sys.argv[1];G=[g for g in json.load(open(B+'/guards.json')) if g['prog']==w0 and (w0=='p' or not g['kind'].endswith('.2 arm'))]
if w0=='x':
    K=[l for i,l in enumerate(open(B+'/bank_x.txt')) if l[0]!='-' or i%8==0]
    open(B+'/bank_xs.txt','w').writelines(K);print('x bank',len(K))
BF={'p':B+'/bank_p.txt','x':B+'/bank_xs.txt'}
L={w:[l.rstrip('\n') for l in open(BF[w])] for w in w0}
with open(B+'/mutbank_%s.jsonl'%w0,'w') as f:
    for g in G:
        w=g['prog'];r=subprocess.run([B+'/runv',g['file'],'0','300000','b'],stdin=open(BF[w]),capture_output=True,text=True)
        out=[l.split() for l in r.stdout.splitlines()];stop=[o for o in out if o[1].startswith('stop')];out=[o for o in out if not o[1].startswith('stop')]
        bad=[(int(a)-1,int(b),t) for a,b,t in out];acc=[x for x in bad if x[1]>=0];fal=[x for x in acc if x[2]=='F'];mal=[x for x in acc if x[2]=='n']
        s=lambda x:x and [x[0][1],L[w][x[0][0]].split(' ',2)[2]] or None
        g=dict(g,bank_outside=len(acc),bank_false=len(fal),bank_nocode=len(mal),bank_lost=len(bad)-len(acc),bank_stop=len(stop),first_false=s(fal),first_nocode=s(mal),first_outside=s(acc),rc=r.returncode);g.pop('file')
        f.write(json.dumps(g)+'\n');f.flush()
