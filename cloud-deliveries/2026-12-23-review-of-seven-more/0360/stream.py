"""Run chosen certificates on the evaluator, reading its record as a stream. usage: stream.py EVALUATOR AUTHOR_DIR [wide]"""
import sys,json,subprocess,re,threading
from graphrun import *
sys.set_int_max_str_digits(0)
def run(exe,d):
    raw=json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()
    p=subprocess.Popen([exe,d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(raw))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    threading.Thread(target=lambda:(p.stdin.write(raw),p.stdin.close())).start()
    n=0;paid=com=None;last=b'';tail=b''
    # only the end of each line is needed for sums; pairs are found by their key
    while 1:
        x=p.stdout.read(1<<20)
        if not x: break
        n+=len(x);t=tail+x
        for m in re.finditer(rb'"committed_pair":\[(\d+),(\d+)\]',t): paid=[int(m[1]),int(m[2])]
        for m in re.finditer(rb'"committed_prefix_after":(\d+)[,}]',t): com=int(m[1])
        tail=t[-400:]
    i=tail.rfind(b'"projection":');return dict(exit=p.wait(),paid=paid,commits=com,bytes=n,end=tail[i:].decode('utf8','replace'),err=p.stderr.read()[:300])
if __name__=='__main__':
    doc=json.load(open(sys.argv[2]+'/PROGRAM.json'));f=(1,0,5,3,1);g=(1,0,-7,3,1);phi12=(1,0,-1,0,1)
    two=[(2,[(1,1),(1,1,0,1)]),(3,[(1,0,1),(1,0,1)])]
    fac=lambda b:cert((0,1<<b-1,1),'fac',(0,1),(1<<b-1,1))
    L=[('F by 7 alone',cert(f,'mod',[(7,[f])])),('G by 2 and 3',cert(g,'mod',two)),('G by 5 whole',cert(g,'mod',[(5,[tuple(c%5 for c in g)])])),('G by 7 whole',cert(g,'mod',[(7,[tuple(c%7 for c in g)])]))]
    L=[('family width 1024',fac(1024))]+L if len(sys.argv)<4 else [('family width 416392',fac(416392)),('family width 416393',fac(416393))]
    for n,v in L:
        r,W,C,E=metered(doc,v);wide=n.startswith('family width 4')
        e=run(sys.argv[1],start(doc,v,*((10**7,10**7) if wide else (W,C))));print(n,'model',show(r),W,C,E,'evaluator',e['exit'],e['paid'],e['commits'],e['end'][:120],e['bytes'],'bytes',e['err'],flush=True)
