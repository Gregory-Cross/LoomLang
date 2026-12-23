"""All comparison and plant controls; no external library. Pure Python except optional unchanged native replay."""
import argparse,collections,copy,fcntl,hashlib,json,os,resource,subprocess,sys,tempfile,time
from pathlib import Path
from bounds import Unknown,bits,values,width,overall
from calculator import certify
from checker import check
from hand import hand
from faults import FAULTS,policy

def sha(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads(p.read_bytes())
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def jline(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n'
def write_rows(p,rows):
    with p.open('w') as f:
        for r in rows:f.write(jline(r))
def read_rows(p):return [json.loads(s) for s in p.read_bytes().splitlines()]
def obs_model(m):return {'status':m['status'],'paid':m['paid']+[sum(e['status']=='commit' for e in m['events'])],'width':bits(m['result']) if m['status']=='return' and type(m['result']) is int else 1 if m['status']=='return' else None}
def within(B,o):
    if o['status'] in ('cap','unknown') or B is None:return None
    lo,hi=B['prefix']; x=o['paid'];result=all(a<=b<=c for a,b,c in zip(lo,x,hi));w=o['width']
    if w is not None:result=result and B['result_width'] is not None and B['result_width'][0]<=w<=B['result_width'][1]
    return result

def prepare(a):
    import maker,model,static_check
    docs=a.work/'docs';docs.mkdir(exist_ok=True);certs=a.work/'certs';certs.mkdir(exist_ok=True)
    handrows=hand();data=[('random',seed,*maker.make(seed),None) for seed in range(312000,315000)]
    data.extend(('hand',i,d,'hand',p) for i,(d,p) in enumerate(handrows,1));assert len(data)==3100
    rows=[];cases=[]
    for typ,idx,d,ending,pred in data:
        name=('R%06d'%idx) if typ=='random' else d['start'];raw=maker.wire(d);(docs/(name+'.json')).write_bytes(raw)
        admission=static_check.validate(d,raw);m=model.run(d);o=obs_model(m);B=None;cert=None;problem=None;exact_input=None;valid=False
        if pred is not None:
            predicted=(pred['status'],list(pred['paid']),pred['result_width'])
            pred_ok=predicted==(o['status'],o['paid'],o['width'])
        else:pred_ok=None
        try:
            cert=certify(d);B=cert['bounds'];valid=check(d,cert)
            if not valid:problem='certificate-refused'
            (certs/(name+'.json')).write_text(jline(cert))
            if not B['preentry'] and (B['ideal'][0]!=B['ideal'][1] or (B['result_width'] is not None and B['result_width'][0]!=B['result_width'][1])):
                arg=(values(d)[d['admissions'][d['offered'][0]]],)
                x=certify(d,d['program']['entry'],arg);assert check(d,x,d['program']['entry'],arg);exact_input=overall(d,x['bounds']['body'])
        except (Unknown,RecursionError) as exc:problem=str(exc)
        o['result']=m['result'] if o['status']=='return' else None
        row={'id':name,'bank':typ,'seed':idx,'raw_sha256':sha(raw),'bytes':len(raw),'intended':ending,'admission':admission,'predicted':pred,'prediction_ok':pred_ok,
             'model':o,'bounds':B,'certificate_valid':valid,'problem':problem,'model_in_bounds':within(B,o),'certificate_sha256':sha((certs/(name+'.json')).read_bytes()) if cert else None,
             'proof_rows':len(cert['table']) if cert else 0,'proof_rank':max((r['rank'] for r in cert['table']),default=-1) if cert else None,'exact_input':exact_input}
        rows.append(row)
        if typ=='hand' or idx<312300:cases.append((row,d,m))
    write_rows(a.work/'model.jsonl',rows)
    issues=[{k:r[k] for k in ('id','problem','model_in_bounds','prediction_ok')} for r in rows if r['problem'] or r['model_in_bounds'] is not True or r['prediction_ok'] is False]
    print('model',len(rows),'issues',len(issues),issues[:20],flush=True)
    faults=[]
    for plant in FAULTS:
        fid=plant[0];details=[]
        for row,d,m in cases:
            form='repeat-once' if fid.startswith('F26-') else 'drop-call-failure' if fid.startswith('F27-') else None
            try:
                cert=certify(d,policy=policy(plant),fault=form);B=cert['bounds'];verified=check(d,cert);sound=within(B,row['model']);changed=B!=row['bounds']
                details.append(dict(id=row['id'],notice=not verified,coverage_violation=sound is False,changed=changed,mutant=B['prefix'] if changed else None))
            except (Unknown,RecursionError) as exc:details.append(dict(id=row['id'],unknown=str(exc),notice=False,coverage_violation=False,changed=False))
        fault={'fault':plant,'checked':len(details),'checker_refused':sum(x['notice'] for x in details),'observed_coverage_violations':sum(x['coverage_violation'] for x in details),'changed_bounds':sum(x['changed'] for x in details),'unknown':sum('unknown' in x for x in details),'first_refusal':next((x for x in details if x['notice']),None),'first_violation':next((x for x in details if x['coverage_violation']),None),'rows':details}
        faults.append(fault);print(fid,'refused',fault['checker_refused'],'violations',fault['observed_coverage_violations'],'unknown',fault['unknown'],flush=True)
    write_rows(a.work/'faults.jsonl',faults)
    # Structural proof mutation controls; pick a hand loop with nontrivial dependency table.
    test=next(r for r in rows if r['bank']=='hand' and r['proof_rows']>=3);d=load(docs/(test['id']+'.json'));c=load(certs/(test['id']+'.json'));negative=[]
    alternatives=[]
    x=copy.deepcopy(c);x['table'].pop(0);alternatives.append(('missing-node',x))
    x=copy.deepcopy(c);x['table'][0]['rank']=x['table'][-1]['rank'];alternatives.append(('nondecreasing-rank',x))
    x=copy.deepcopy(c);x['table'][0]['rank']=-1;alternatives.append(('negative-rank',x))
    x=copy.deepcopy(c);x['table'][0]['summary'][1][0][0]+=1;alternatives.append(('changed-summary',x))
    x=copy.deepcopy(c);x['bounds']['prefix'][1][0]+=1;alternatives.append(('changed-bounds',x))
    x=copy.deepcopy(c);x['args']=[[['n',0,0]]];alternatives.append(('changed-root-argument',x))
    x=copy.deepcopy(c);x['table'].append(copy.deepcopy(x['table'][0]));alternatives.append(('duplicate-row',x))
    x=copy.deepcopy(c);extra=copy.deepcopy(x['table'][0]);extra['definition']='not-a-definition';x['table'].append(extra);alternatives.append(('unknown-definition',x))
    for n,x in alternatives:negative.append({'case':n,'accepted':check(d,x)})
    # A literal same-argument self-call has no decreasing exact call-state proof; do not run it.
    base=copy.deepcopy(d);base['program']['definitions']={'main':{'parameters':['p'],'root':'a','sites':{'a':['call','main',['b']],'b':['local','main.p']}}};
    try:certify(base);cycle='unexpected-certificate'
    except Unknown as exc:cycle=str(exc)
    dump(a.work/'proof-controls.json',{'chosen':test['id'],'positive':check(d,c),'negative':negative,'cycle_control':cycle,'cycle_doc':base})

def capture(exe,d,raw):
    with tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as err:
        try:
            p=subprocess.run([str(exe),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(raw))],input=raw,stdout=out,stderr=err,timeout=2,check=False);code=p.returncode;problem=None
        except subprocess.TimeoutExpired:code=None;problem='timeout'
        out.seek(0);err.seek(0);body=out.read(8000001);diag=err.read(8000001)
    meta={'exit':code,'sha256':sha(body),'bytes':len(body),'stderr_sha256':sha(diag),'stderr_bytes':len(diag)}
    if problem or code is None or code<0 or len(body)>8000000 or len(diag)>8000000 or code in (3,4):return dict(meta,status='unknown',problem=problem or 'resource-or-fatal')
    try:records=[json.loads(s) for s in body.splitlines()]
    except (ValueError,UnicodeError):return dict(meta,status='unknown',problem='invalid-json')
    events=[r for r in records if r['kind']=='private-event'];projections=[r for r in records if r['kind']=='public-projection'];pre=[r for r in records if r['kind']=='pre-entry']
    pay=[sum(r['event_debit'][i] for r in events) for i in (0,1)]+[sum(r['committed_prefix_after']-r['committed_prefix_before'] for r in events)]
    if events and pay[:2]!=events[-1]['committed_pair']:return dict(meta,status='unknown',problem='inconsistent-committed-pair')
    if code!=0:return dict(meta,status='unknown',problem='nonzero-exit',diagnostic=diag.decode(errors='replace')[:250],paid=pay,width=None)
    if len(pre)==1 and not events and not projections:return dict(meta,status='pre-entry:'+pre[0]['report']['cause'],paid=pay,width=None,problem=None)
    if len(projections)!=1:return dict(meta,status='unknown',problem='projection-count')
    x=projections[0]['projection']
    if 'result' in x:res=x['result'];w=bits(res) if type(res) is int else 1;status='return'
    elif 'failure' in x:w=None;status='unmatched'
    elif 'stop' in x:
        w=None;stop=x['stop'];axis=stop.get('axis');status='cut:'+{'W':'work','C':'construction'}.get(axis,axis) if axis else 'stop:'+events[-1].get('terminal',{}).get('stop',{}).get('scheduled_stage','before-quote')
        status={'stop:after_full_hold':'stop:hold','stop:after_commit':'stop:commit'}.get(status,status)
    else:return dict(meta,status='unknown',problem='no-ending')
    return dict(meta,status=status,paid=pay,width=w,problem=None)

def native(a):
    assert sha(a.exe.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
    rows=read_rows(a.work/'model.jsonl');out=a.work/'native.jsonl';done={x['id'] for x in read_rows(out)} if out.exists() else set()
    todo=[r for r in rows if r['id'] not in done]
    with out.open('a') as file:
        for start in range(0,len(todo),25):
            with a.lock.open('a') as lock:
                fcntl.flock(lock,fcntl.LOCK_EX)
                for row in todo[start:start+25]:
                    raw=(a.work/'docs'/(row['id']+'.json')).read_bytes();assert sha(raw)==row['raw_sha256'];o=capture(a.exe,json.loads(raw),raw);m=row['model']
                    match=None if o['status']=='unknown' else o['paid']==m['paid'] and o['width']==m['width']
                    bound=within(row['bounds'],o);file.write(jline({'id':row['id'],'actual':o,'model_price_width_match':match,'in_bounds':bound}));file.flush()
                fcntl.flock(lock,fcntl.LOCK_UN)
            if start%250==0:print('native',start+min(25,len(todo)-start),'of',len(todo),flush=True)
    status=read_rows(out);print('native total',len(status),'unknown',sum(x['actual']['status']=='unknown' for x in status),'model mismatches',sum(x['model_price_width_match'] is False for x in status),'bound violations',sum(x['in_bounds'] is False for x in status),flush=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','native']);p.add_argument('--prior',type=Path,required=True);p.add_argument('--work',type=Path,required=True);p.add_argument('--exe',type=Path);p.add_argument('--lock',type=Path);a=p.parse_args()
    resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3));resource.setrlimit(resource.RLIMIT_FSIZE,(8000001,8000001));sys.path.insert(1,str(a.prior.resolve()));a.work.mkdir(exist_ok=True)
    if a.mode=='prepare':prepare(a)
    else:native(a)
if __name__=='__main__':main()
