"""Targeted escaped choice name in failure projection, independent of fresh panel."""
import panel,json
for profile in ('a3b-pair','a4-pair'):
 for name in ('odd"label','odd\\label','ωname'):
  d=panel.draw.draw(10,profile);d['declarations']=[[name,1]];d['pool']['odd']=['case',name,1,0,'x'];d['admissions']['h']='odd'
  raw=(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode()
  try:
   exe,h=panel.driver.build_bundle(panel.au,raw,panel.folder,panel.shim,profile);_,offer,_=panel.em.prepare(raw,'ordinary');rc,x,er,ready,l=panel.driver.native(exe,offer);rr,y,re=panel.driver.reference(panel.ref,raw,d,'ordinary')
   print(profile,'name kind',('quote' if '"'in name else 'backslash' if '\\'in name else 'unicode'),'codes',rc,rr,'whole',panel.compare(x,y),'clean',panel.live_ok(l,x,ready,rc),flush=True)
  except Exception as e:print(profile,type(e).__name__,str(e)[:100],flush=True)
