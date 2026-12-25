"""beside_faults.py DUMP FILES: is beside.py able to fail? Faults in page.py, each must give another meaning or another refusal somewhere."""
import subprocess,sys,tempfile,shutil,os
H=os.path.dirname(os.path.abspath(__file__)); s=open(H+'/page.py').read()
F=[('control',"",""),('a branch binder has the number of the branch, not its position',"b'.b%d'%i","b'.b%d'%b[0]"),('digits highest first',"int(s[::-1],2)","int(s,2)"),
 ('a let sees itself',"i=go(e[1],scope); return ('let',i","i=go(e[1],scope+[(d+b'.'+s,('let',s))]); return ('let',i"),
 ('operands exchanged',"return ('prim',op,l,go(a[1],scope))","r=go(a[1],scope); return ('prim',op,r,l)"),('W and C exchanged',"W=g.get('W'),C=g.get('C')","W=g.get('C'),C=g.get('W')"),
 ('form feed is a blank',"b' \\t\\n\\r'","b' \\t\\n\\r\\x0c'"),('a high zero is taken',"or s[-1:]!=b'1' and s!=b'0'",""),('two contents may be equal',"if len(set(done.values()))!=len(done): bad('V4')","pass"),
 ('surrogates are taken',"(0xED,0xED,3,0x80,0x9F)","(0xED,0xED,3,0x80,0xBF)")]
for t,a,b in F:
    assert a in s,t
    with tempfile.TemporaryDirectory() as d:
        shutil.copy(H+'/beside.py',d); open(d+'/page.py','w').write(s.replace(a,b,1) if a else s)
        o=subprocess.run([sys.executable,'-B',d+'/beside.py',*sys.argv[1:]],capture_output=True,text=True).stdout.split('\n')
        n=sum(int(l.split()[0]) for l in o if l.split(' ')[0].isdigit() and ('TWO' in l or 'TAKES' in l))
        print('%5d differ: %s'%(n,t),flush=True)
