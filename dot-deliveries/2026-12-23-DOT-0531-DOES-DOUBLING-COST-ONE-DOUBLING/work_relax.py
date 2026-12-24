"""Global value-unbounded work relaxation with finite budget B.
Witness upper uses one length and add/sub of 0,1/self, all stored operands.
No pool tuples except empty/none. Formula from E3 table, see WORK.md.
"""
import heapq
B=260
def bits(n):return max(1,n.bit_length())
def ar(a,b,op):
 x,y=bits(a),bits(b);m=max(x,y);p=bits(2*(x+y+2))
 return x+y+(m+1 if op=='+' else x)+4*p+2*(m+1)
def length(j):return 3*j+bits(j)+1
d={0:0,1:0}
for j in range(2,B//3+1):
 if length(j)<=B:d[j]=length(j)
heap=[(v,k) for k,v in d.items()];heapq.heapify(heap)
S=[]
while heap:
 v,a=heapq.heappop(heap)
 if d[a]!=v:continue
 for c in S+[a]:
  for x,y in {(a,c),(c,a)}:
   for op,z in [('+',x+y),('-',max(0,x-y))]:
    if z in (x,y,0,1):continue
    t=v+ar(x,y,op)+1
    if t<=B and t<d.get(z,B+1):
     d[z]=t;heapq.heappush(heap,(t,z))
 S.append(a)
# actual upper through one length seed and unary known operand arithmetic.
u={0:2,1:2};P={0:[],1:[]}
for j in range(2,B//3+1):
 val=length(j)+2
 if val<=B:u[j]=val;P[j]=[('len',j)]
heap=[(v,k) for k,v in u.items()];heapq.heapify(heap)
while heap:
 v,a=heapq.heappop(heap)
 if u[a]!=v:continue
 for op,x,y in [('+',a,a),('+',a,1),('-',a,1)]:
  z=x+y if op=='+' else max(0,x-y)
  t=v+ar(x,y,op)+2
  # Correct: previous final computation can be bound directly, no extra final read.
  # For a=0/1 the baseline includes existing input read, remove it.
  if a<=1:t-=1
  if t<=B and t<u.get(z,B+1):
   u[z]=t;P[z]=P[a]+[(op,x,y)];heapq.heappush(heap,(t,z))
print('settled',len(S),'max',max(S),'budget',B)
for n in range(17,131):
 lo=d.get(n,B+1)+2 if n in d else None;hi=u.get(n)
 lo2=d.get(2*n,B+1)+2 if 2*n in d else None;hi2=u.get(2*n)
 if lo is None or hi is None:continue
 delta=ar(n,n,'+')+2
 status='EXACT LAW' if lo==hi and lo2==hi2 and hi2==hi+delta else 'OPEN'
 if hi2 is not None and hi2<lo+delta:status='FAIL'
 print(n,lo,hi,lo2,hi2,delta,status,P.get(n),P.get(2*n))
