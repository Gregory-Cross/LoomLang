# The three towns of the article, and the short formula. Usage: walk.py EVALUATOR SCRATCH-FOLDER
import json,subprocess,sys
import pathlib; R=str(pathlib.Path(__file__).resolve().parents[2]);EV,S=sys.argv[1:]
bits=lambda x:max(1,x.bit_length())
n,m,p,M=3,3,2,7
B=bits(max(6,m,(p+3)*M));q=bits(4*B+4);k=9*m+3*n+2*p+10
W,C=k*(25*B+18*q+55),k*(2*B+6);print('B',B,'q',q,'k',k,'allow',W,C)
def run(name,P,W,C,dist=5,path=(1,2)):
    d={"data":{"question":{"n":3,"s":1,"t":3,"edges":[[1,2,2],[2,3,3],[1,3,7]],"claim":"distance","distance":dist},"evidence":{"S":[1]*3,"T":[1]*3,"P":P,"path":list(path)}},"grant":{"W":W,"C":C}}
    f=f'{S}/w.json';json.dump(d,open(f,'w'))
    r=subprocess.run([sys.executable,R+'/examples/run.py','09-shortest-walk','--input',f,'--evaluator',EV],capture_output=True,text=True);print(name,(r.stdout+r.stderr).strip())
run('right',[0,2,5],W,C)
run('bad label B=3',[0,3,5],W,C)
run('claim 7 by edge 3',[0,2,7],W,C,7,(3,))
run('little',[0,2,5],1000,C)
# simplification 4(a+p+2), n>=2
full=lambda n:(lambda a:3+a+2+3*(max(a,2)+1)+4*bits(2*(a+4)))(bits(n))
short=lambda n:4*(bits(n)+bits(2*bits(n)+8)+2)
print(all(full(n)==short(n) for n in range(2,300000)),all(full(2**e)==short(2**e) for e in range(1,3000)),full(0),full(1))
