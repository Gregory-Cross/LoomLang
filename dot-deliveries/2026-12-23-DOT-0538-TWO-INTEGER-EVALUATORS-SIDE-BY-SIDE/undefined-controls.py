import pathlib,sys,json
sys.path.insert(0,str(pathlib.Path(__file__).parent/'model'));from generate import doc
for live in [False,True]:
 d=doc('undefined-'+str(live),'idivmod',3,0);d['grant']={'W':10000,'C':10000};d['pool'].update({'empty':['tuple',[]],'u':['case','undefined',1,0,'empty']});s=d['program']['definitions']['d']['sites']
 if live:d['builtin_pool']=['u']
 for o in ['ordinary','linked-exact']:print(json.dumps({'suite':'undefined-root','name':d['start'],'scenario':'ample','op':'idivmod','observer':o,'doc':json.dumps(d,separators=(',',':'))},separators=(',',':')))
