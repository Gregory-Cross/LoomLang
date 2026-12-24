# Candidate arithmetic from the frozen FORMULA09-FREEZE, not a proof.
import json,re,sys

def bits(n):return max(1,n.bit_length())
def plus(*ps):return tuple(sum(p[i] for p in ps) for i in range(2))
def scale(k,p):return tuple(k*x for x in p)
def grant(row, negative_local=78):
 n,m,p,M=(row[k] for k in ('n','m','p','M'))
 D=bits(max(6,n,m,p,M,3*M,(p+1)*M)); U=(1,0); Q=(4*D+4+4*bits(4*D+4),2); A=(5*D+3+4*bits(4*D+4),D); S=(5*D+2+4*bits(4*D+4),D); J=(2*D+2,0); L=(D+1,D); T=(3*D+4,4); F=(D+2,2)
 def bill(*counts):return plus(*(scale(c,b) for c,b in zip(counts,[U,Q,A,S,J,L,T,F])))
 def split(k,step,end):return plus(scale(k,step),end)
 sc=plus(scale(5,U),Q); vertex=plus(scale(9,U),scale(2,sc)); natok=plus(scale(3,U),sc)
 signed=plus(bill(21,0,0,0,2,1,0,0),scale(3,sc),scale(2,natok)); end=plus(scale(3,U),Q)
 mask=plus(scale(8,U),L,sc,split(n,plus(bill(14,1,1,0,1,0,0,0),sc),end))
 pot=plus(scale(8,U),L,sc,split(n,plus(bill(13,1,1,0,1,0,0,0),signed),end))
 edgevalid=plus(bill(19,0,0,0,3,1,0,0),sc,scale(2,vertex),signed)
 edgesvalid=split(m,plus(bill(15,1,1,0,1,0,0,0),edgevalid),end)
 fwd=plus(bill(11,0,0,2,2,0,0,0),scale(2,sc)); ineq=plus(bill(13,0,4,0,6,0,0,0),sc)
 fe=plus(bill(42,0,0,6,9,0,0,0),scale(2,fwd),scale(4,sc),ineq)
 ef=split(m,plus(bill(16,1,1,0,1,0,0,0),fe),end); fw=split(m,plus(bill(17,1,1,0,3,0,0,0),fwd),end)
 def bounded(k):return plus(scale(14,U),L,sc,split(k,plus(bill(37,1,3,1,7,0,0,0),vertex,sc),bill(5,1,0,0,0,0,1,0)))
 if row['route']=='finite':branch=plus(bill(101,0,2,8,18,2,0,1),scale(10,sc),scale(2,mask),pot,ef,bounded(p))
 elif row['route']=='noPath':branch=plus(bill(29,0,0,2,3,1,0,0),scale(3,sc),mask,fw)
 else:
  # All frozen negative panel inputs use empty prewalk, 1-edge cycle, and n-1 postwalk.
  branch=plus(bill(negative_local,0,0,2,10,5,0,0),scale(9,sc),vertex,bounded(row['pre']),bounded(row['cyc']),bounded(row['post']))
 dispatch=plus(scale(33,U),J,scale(3,sc),branch)
 return plus(U,bill(43,0,0,0,5,2,0,0),scale(2,sc),scale(2,vertex),natok,edgesvalid,dispatch)
if __name__=='__main__':
 rows=json.load(open(sys.argv[1])); raw=open(sys.argv[2]).read(); found=re.findall(r'some \(LoomE3.Value.case\s+\{ name := "([^"]+)".*?\{ W := (\d+), C := (\d+) \}\)',raw,re.S); assert len(rows)==len(found)==45
 for row,(tag,w,c) in zip(rows,found):
  w,c=int(w),int(c); b=grant(row); b90=grant(row,90); row.update(tag=tag,price=[w,c],paper_candidate=list(b),ratio=[b[0]/w,b[1]/c],fits=b[0]>=w and b[1]>=c,final_candidate=list(b90),final_ratio=[b90[0]/w,b90[1]/c],final_fits=b90[0]>=w and b90[1]>=c)
 print(json.dumps(rows,indent=2))
