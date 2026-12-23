"""writes a faulty pair of programs to the folder given: descent counted as 1, and the 1/N point without its left flag"""
import json,os,sys
from own import load
ck=load('CHECKER.json');co=load('CONSTRUCTOR.json')
ck['definitions']['adj']['sites']['o11']=['literal','n1']
s=co['definitions']['part']['sites'];s[s['s40'][1][2]]=['literal','n0']
os.makedirs(sys.argv[1],exist_ok=True)
for n,x in(('CHECKER',ck),('CONSTRUCTOR',co)): json.dump(x,open(f'{sys.argv[1]}/{n}.json','w'))
