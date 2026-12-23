import sys,json; S=sys.argv[1]; T='/home/user/LoomLang/cloud-deliveries/2026-12-23-set-for-seven/tools'; sys.path[:0]=[T]
import show,writer
from multiprocessing import Pool
def one(a):
    t,d=a
    j=json.loads(d)
    if j['start'].startswith('limit-shl'): return None
    try: return sorted(show.show(d,writer.CHOICES))
    except writer.Silent as e: return ['silent']
if __name__=='__main__':
    pool=[json.loads(l) for l in open(sys.argv[2])]
    with Pool(3) as P: r=P.map(one,pool,20)
    json.dump(r,open(sys.argv[3],'w')); from collections import Counter; C=Counter(k for x in r if x for k in x); print(len(C),'keys'); print(' '.join(f'{k}:{v}' for k,v in sorted(C.items())))
