from continuation import *
def main():
    assert 'FINISHED continuation' in (D/'CONTINUATION-LOG.txt').read_text()
    assert sha(PEER.read_bytes())==PEER_SHA
    signal.signal(signal.SIGALRM,handler)
    old={id(r):r for r in rows('CONTINUATION-RUNS-*.jsonl')}
    keys={(r['kind'],r['key']) for r in rows('curves-*.jsonl')}|{('gcd',r['key']) for r in rows('gcd-[0-9]*.jsonl')}
    todo=[r for r in getplan() if id(r) in keys and old[id(r)]['outcome']=='NOT RUN-budget']
    assert len(set(map(id,todo)))==len(todo)
    done={id(r) for r in rows('PRIORITY-RUNS-*.jsonl')};active=0;i=len(done);todo=[r for r in todo if id(r) not in done]
    print('priority unlaunched only',len(todo),flush=True)
    def save(r):
        nonlocal i
        with (D/f'PRIORITY-RUNS-{i//75:03}.jsonl').open('a') as f:f.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n')
        i+=1
        if not r['passed'] and not r['outcome'].startswith('NOT RUN'):print('nonpass',id(r),r['outcome'],r.get('incomplete'),flush=True)
    while todo:
        with open(LOCK,'a+b') as lk:
            fcntl.flock(lk,fcntl.LOCK_EX);beg=time.monotonic();w=None;n=0
            while todo and n<50 and (n==0 or time.monotonic()-beg<5):
                r=todo.pop(0);n+=1
                if active+time.monotonic()-beg>=360:save(fail(r,'NOT RUN-budget'));continue
                if 'price' not in r:save(fail(r,'NOT RUN-model-cap'));continue
                if r['price'][2]>20000 or r['bytes']>1048576:save(fail(r,'NOT RUN-frontier'));continue
                if w is None:w=Worker()
                q,broke=w.one(r);save(q)
                if broke:w=None
            if w is not None:
                code,diag=w.close()
                if code!=0:print('batch close fatal',code,diag,flush=True)
            active+=time.monotonic()-beg
        print('priority',i,'pending',len(todo),'active_s',round(active,3),flush=True)
    print('FINISHED priority',i,'active_s',round(active,3),flush=True)
if __name__=='__main__':main()
