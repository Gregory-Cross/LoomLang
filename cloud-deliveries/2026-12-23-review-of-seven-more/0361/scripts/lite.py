"""Run one start; keep only the last private event and the projection (streams are read line by line)."""
import subprocess,json,threading
EXE='../../ev/evaluator'
def run(doc,timeout=300):
    raw=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
    p=subprocess.Popen([EXE,doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(raw))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    t=threading.Thread(target=lambda:(p.stdin.write(raw),p.stdin.close()));t.start()
    ev=last=None;n=0
    for l in p.stdout:
        n+=len(l);last=l
        if b'"kind":"private-event"' in l: ev=l
    err=p.stderr.read().decode()[:400];rc=p.wait();t.join()
    o={'exit':rc,'stderr':err,'bytes':n,'paid':[0,0],'commits':0,'status':'tool-error','result':None}
    if ev: e=json.loads(ev);o['paid']=e['committed_pair'];o['commits']=e['committed_prefix_after']
    if rc==0 and last:
        q=json.loads(last);o['status']=q['kind']
        if 'projection' in q: q=q['projection'];o['status']='return' if 'result' in q else 'failure' if 'failure' in q else 'stop';o['result']=q.get('result')
    return o
