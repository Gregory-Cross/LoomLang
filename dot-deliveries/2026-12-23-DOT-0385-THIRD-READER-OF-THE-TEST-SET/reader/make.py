import json,pathlib,hashlib,fcntl,resource,tempfile,subprocess
r=pathlib.Path.cwd();p=r/'q0385-reader';exe=r/'workshop-base356/build/evaluator'
assert hashlib.sha256(exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
def main(rules,sites):
 return dict(parameters=['p'],rules=rules,sites=sites)
def rule(pat,b):return dict(patterns=[pat],body=b)
con=['con','option',0,[]]; var=['var','v']
def doc(name,matched):
 f=main([rule(con,'r0'),rule(con,'r1')]+([rule(var,'r2')] if matched else []),{'r0':['literal','zero'],'r1':['literal','zero'],**({'r2':['local','f.r2.v']} if matched else {})})
 return dict(batch='DOT0385-reader',start=name,context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a3b-pair'),export='b',program='reader',schedule='no-external-interruption',scope='serial-root'),pool={'zero':0,'seven':7},admissions={'input':'seven'},offered=['input'],grant={'W':100,'C':100},declarations=[],program={'entry':'main','definitions':{'main':dict(parameters=['p'],root='call',sites={'call':['call','f',['a']],'a':['local','main.p']}),'f':f}},selection=['main','call',1],builtin_pool=[])
def cap():resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(8<<20,8<<20))
raws={}
for n,matched in [('matched',True),('unmatched',False)]:
 d=doc(n,matched);raw=json.dumps(d,separators=(',',':')).encode();(p/(n+'.json')).write_bytes(raw)
 with open(r/'loom-workshop-r5/build.lock','r') as l,tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
  fcntl.flock(l,fcntl.LOCK_EX);rc=subprocess.run([str(exe),d['batch']+'/'+n,'ordinary','program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=12,preexec_fn=cap).returncode
  o.seek(0);b=o.read();e.seek(0);err=e.read();fcntl.flock(l,fcntl.LOCK_UN)
 assert rc==0 and not err
 (p/(n+'.jsonl')).write_bytes(b);raws[n]=b
def rows(n):return [json.loads(x) for x in raws[n].split(b'\n') if x]
def event_idx(a):return next(i for i,v in enumerate(a) if v.get('kind')=='private-event')
def structure_idx(a):return next(i for i,v in enumerate(a) if v.get('transition')=='rule-selection')
meta=[]
def save(n,label,fun):
 a=rows(n);fun(a);out=('\n'.join(json.dumps(v,ensure_ascii=False,separators=(',',':'),sort_keys=True) for v in a)+'\n').encode()
 (p/(label+'.jsonl')).write_bytes(out);meta.append(dict(name=label,source=n,old_sha=hashlib.sha256(raws[n]).hexdigest(),new_sha=hashlib.sha256(out).hexdigest(),projection_preserved=a[-1]==rows(n)[-1],changed_bytes=out!=raws[n]))
def b(a):
 i=next(i for i,v in enumerate(a) if v.get('kind')=='private-event' and v.get('event')=='local');a[i]['source']['binder']='main.wrong'
save('matched','A-extra',lambda a:a[event_idx(a)].update(future_observation=0))
save('matched','B-binder',b)
save('matched','C-duplicate',lambda a:a.insert(structure_idx(a),a[structure_idx(a)].copy()))
save('unmatched','D-order',lambda a:a[structure_idx(a)]['rejected'].reverse())
save('matched','E-match',lambda a:a[structure_idx(a)]['selected'].update(rule=0))
(p/'MUTATIONS.json').write_text(json.dumps(meta,indent=2)+'\n')
print(json.dumps(meta,indent=2))
