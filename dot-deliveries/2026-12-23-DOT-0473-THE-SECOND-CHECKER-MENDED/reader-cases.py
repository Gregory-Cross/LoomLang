from reproduce import *
import random
R=Q/'reader-cases';R.mkdir(exist_ok=True)
q=list(cases());d,c=read('self')
out=[(q[0][1],q[0][2],digest(q[0][1])),(q[2][1],q[2][2],digest(q[2][1])),(q[3][1],q[3][2],digest(q[3][1])),(d,c,None),(d,c,digest(d)),(d,c.replace('loom_a1_tickets[7]','loom_a1_tickets[3]').replace('nodes,8,7,loom_a1_tickets','nodes,8,3,loom_a1_tickets'),digest(d))]
random.Random(473).shuffle(out)
for i,(d,c,subject) in enumerate(out):
 (R/f'{i}.json').write_bytes(a1_emit.written(d));(R/f'{i}.c').write_text(c);(R/f'{i}.subject.json').write_text(json.dumps({'subject':subject})+'\n')
print(len(out))
