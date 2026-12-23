from audit import bits,r19
import random,collections,json,pathlib
counts=collections.Counter()
def check(x,y,z):
 w,c=r19(x,y,z)
 assert c==bits(x+y)-bits(y+z)
 if c<0:assert w<0,(x,y,z,w,c)
 if c>0:assert w>0,(x,y,z,w,c)
 counts[((w>0)-(w<0),(c>0)-(c<0))]+=1
for x in range(64):
 for y in range(64):
  for z in range(64):check(x,y,z)
r=random.Random(40519)
for _ in range(20000):check(*(r.getrandbits(r.randrange(1,257))for i in range(3)))
pathlib.Path('R1-WIDTH-CHECK.json').write_text(json.dumps({'small':64**3,'wide':20000,'counts':[{'signW':w,'signC':c,'n':n}for (w,c),n in sorted(counts.items())]},indent=1)+'\n')
print(counts)
