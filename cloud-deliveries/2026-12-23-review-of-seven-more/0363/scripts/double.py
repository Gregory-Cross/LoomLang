"""(1) both position-column checks removed at once; (2) both table-length checks removed at once; (3) parity-bit check removed: false claims over the banks, and what (1) saves."""
import subprocess
from lib import *
from flat import flat
from big import J
def run(name,w,m,files):
    f=B+'/dbl.txt';open(f,'w').write(flat(PR[w],m))
    for b in files:
        r=[l.split() for l in subprocess.run([B+'/runv',f,'0','3000000','b'],stdin=open(B+'/'+b),capture_output=True,text=True).stdout.splitlines()]
        print(name,b,'accepted against specification',sum(x[1][0] not in'-s' for x in r),'of these false claims',sum(x[2:]==['F'] for x in r),'not a code',sum(x[2:]==['n'] for x in r),'stops',sum(x[1][0]=='s' for x in r))
    return f
f=run('no position column checks','p',[('setScan','s43','true'),('sortScan','s18','true')],['bank_p.txt','bank2_p.txt'])
for a in('golay24-strong','simplex15-strong','rm14-strong'):
    o=J[a][1]();x=fast([o])[0];y=fast([o],'p',f)[0];print('  ',a,'W,C,E',x[1:4],'->',y[1:4],'W saved %.1f%%'%(100-100*y[1]/x[1]))
run('no table length checks','p',[('plain','s6','true'),('blocks','s28','true')],['bank_p.txt'])
run('no parity-bit check','x',[('extPrefix','s20','true')],['bank_x.txt'])
