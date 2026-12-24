"""Retest the one surviving fault with a fixture that actually exercises the missing operation."""
import mutants,panel,driver,json
n,f,a,b,k=next(x for x in mutants.F if x[0]=='compound projection failure position absent');d=dict(panel.stored('a3b-pair'))['a-failure-after-two-rejected-heads-names-three-arguments'];raw=(json.dumps(d,separators=(',',':'))+'\n').encode()
exe,h=driver.build_bundle(panel.au,raw,panel.folder,panel.shim,'a3b-pair',changed=(f,a,b));_,offer,_=panel.em.prepare(raw,'ordinary');rc,x,err,ready,l=driver.native(exe,offer);rr,y,re=driver.reference(panel.ref,raw,d,'ordinary')
assert rc==rr==0 and x!=y
print(n,'compound target caught',panel.compare(x,y),'clean',panel.live_ok(l,x,ready,rc))
