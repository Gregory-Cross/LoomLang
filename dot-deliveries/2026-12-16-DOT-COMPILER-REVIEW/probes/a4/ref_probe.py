"""Own Linux diagnostics on a fresh control, not a conformance execution."""
import copy, hashlib, json, pathlib, resource, subprocess
resource.setrlimit(resource.RLIMIT_AS, (1024**3, 1024**3))
root = pathlib.Path('../repo/reference/ocaml')
d0=json.loads((root/'b8-program-starts.json').read_text())[14]
f=json.loads((root/'b16-admission-starts.json').read_text())
def program(count,via='reserved'):
    d=copy.deepcopy(d0)
    assert d['start']=='G15'
    d.update(start='A4',fixture_key='B8/A4@d991d7712ccf')
    d['pool']['u1'][2]=count
    if via=='literal':d['program']['definitions']['d0']['sites']['n2'][1]='u1'
    if via=='offered':d['admissions']['h0']='u1'
    return d['fixture_key'],d
def admission(g,track='direct', extra=False):
    r=next(r for r in f['case_rows'] if r['id']==g)
    p=f['programs'][r['program']]
    s=f['stores'][r['store']]
    d=copy.deepcopy({k:f[k] for k in ('common','sorts','signatures','membership_tests','index_symbols')})
    d.update(edition=r['edition'],family=r['family'],start='A4',variant=r['variant'],track=track,
       program_id=r['program'],program=p,context=f['contexts'].get(p.get('context'),[]),
       tuple_mapping='supplied' if r['tuple_mapping'] else 'absent',
       manifest_qualifications={i:'supplied-premise' for i in s},
       store=[[i,f['evidence_records'][i]] for i in s])
    if extra:d['membership_tests'][extra]=d['membership_tests']['s7']
    return '/'.join((r['edition'],r['family'],'A4',r['variant'],track)),d
def invoke(image,mode,pair,observer):
    key,d=pair
    cmd=[image+'/evaluator',key,observer,mode,json.dumps(d,separators=(',',':'),ensure_ascii=False).encode().hex()]
    c=subprocess.run(cmd,capture_output=True,timeout=5)
    return {'rc':c.returncode,'stderr':c.stderr.decode(),'sha':hashlib.sha256(c.stdout).hexdigest(),'data':[json.loads(l) for l in c.stdout.splitlines()]}
if __name__=='__main__':
  out={}
  for im in ['regular','probe']:
    out[im]={}
    for obs in ['ordinary','linked-exact']:
      data={}
      for via in ['reserved','literal','offered']:
        for q in [0,1,2]:
          b=invoke(im,'program',program(q,via),obs)
          data[via+str(q)]={'rc':b['rc'],'stdout_sha256':b['sha'],'projection':b['data'][-1]['projection'] if b['data'] else None,
          'events':[(e['site'],e['event_debit']) for e in b['data'][:-1]],'diagnostic':b['stderr'].splitlines()[-1][:150] if b['rc'] else None}
      for n in [0,1]:
        assert data['reserved'+str(n)]==data['reserved2']
        for via in ['literal','offered']:assert data[via+str(n)]['rc']==2 and data[via+'2']['rc']==0
      out[im][obs]=data
    for obs in ['report','record']:
      for tr in ['paper','direct']:
        data={}
        for name,g,extra in [('base','G08',None),('s3','G08','s3'),('proper-s7','G24',None)]:
          b=invoke(im,'admission',admission(g,tr,extra),obs)
          projection=b['data'][-1]['projection']
          report=projection.get('report',projection)
          data[name]={'rc':b['rc'],'stdout_sha256':b['sha'],'report':report}
          assert report['decision']==('refused' if name=='base' else 'conditional')
        out[im][tr+'/'+obs]=data
  assert out['regular']==out['probe']
  print(json.dumps(out,ensure_ascii=False,indent=1))
