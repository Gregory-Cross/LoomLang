"""Usage: archive.py AUTHOR_DIR EV_DIR. Decodes the author's archived starts and results, runs every start on our evaluator, compares."""
import sys,json,base64,gzip,hashlib,collections,os
sys.path[:0]=[sys.argv[2],sys.argv[1]+'/price']
import loomrun,checker_a,checker_b,proposer
X=json.load(open(sys.argv[1]+'/ARCHIVE-INDEX.json')); C=collections.Counter()
def get(k):
    b=gzip.decompress(base64.b64decode(b''.join(open(os.path.join(sys.argv[1],c),'rb').read().strip() for c in X[k]['chunks']))); C[k+(' digest ok' if hashlib.sha256(b).hexdigest()==X[k]['sha256'] else ' DIGEST WRONG')]+=1; return [json.loads(l) for l in b.splitlines()]
for p,q in(('panel','panel_results'),('aimed_panel','aimed_results')):
    P,R=get(p),get(q); C[p,'starts',len(P),'results',len(R)]+=1; pe=collections.Counter()
    for a,z in zip(P,R):
        raw=(json.dumps(a['document'],ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode(); assert hashlib.sha256(raw).hexdigest()==a['sha256']==z['sha']
        r=loomrun.run(raw); n=z['native']; act=(*r['paid'],r['commits'])
        C[p,'paid equal' if list(act)==n['paid'] else 'PAID DIFFERS','stream digest equal' if hashlib.sha256(r['raw']).hexdigest()==n['stdout_sha'] else 'STREAM DIFFERS']+=1; C[p,'ending',n['status']]+=1
        for k,mk,ck in(('a',proposer.build_a,checker_a),('b',proposer.build_b,checker_b)):
            b=z[k]['bounds']; same=json.loads(json.dumps(mk(raw)['bounds']))==b; lo,hi=b['prefix']
            C[p,k,'recorded bound reproduced' if same else 'BOUND DIFFERS','contains' if all(x<=y<=v for x,y,v in zip(lo,act,hi)) else 'OUTSIDE']+=1; C[p,k,'point box']+=lo==hi; C[p,k,'three uppers met']+=list(act)==hi
for k,v in sorted(C.items(),key=str): print(k,v)
