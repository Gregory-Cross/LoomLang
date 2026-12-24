import sys,json
from compare import Model,Translate
from count import nat,case
sys.path.insert(0,sys.argv[1]);from alive import Run
x=('v','x')
rows=[]
for i,k in enumerate([64,128,256,512,1024]*4):
    v=nat(7)
    for _ in range(k):v=case('option',2,1,v)
    defs={'main':(['x'],('call','loop',x,x)),'loop':(['$a','$b'],('call','loop',('v','v'),('tuple',('v','v' if i<10 else 'w'))))}
    m=Model(defs);m.start([v]);peak=m.peak
    L=peak-(i%2);m=Model(defs,L);m.start([v]);a=Run(Translate().document(defs,v,L)).run()
    got=[(e['values'],e['calls'],e['growth'],e['check']['affordable']) for e in a.events if e['check'] is not None]
    rows.append(dict(turns=k,keep_old=i>=10,L=L,checks=len(got),model_peak=m.peak,author_peak=a.largest,match=got==m.checks))
for L in [3,4]:
    d={'main':(['x'],('len',('tuple',x)))};m=Model(d,L);m.start([nat(7)]);a=Run(Translate().document(d,nat(7),L)).run();rows.append({'case':'length','L':L,'peak':a.largest,'ending':list(a.end)})
# page literal div0 interpretation versus authors' actual branch
d={'main':(['x'],('div',x,('n',0)))};m=Model(d,3);m.start([nat(7)]);a=Run(Translate().document(d,nat(7),3)).run()
rows.append({'case':'division-by-zero literal reading','L':3,'page_literal_peak':m.peak,'author_peak':a.largest,'author_ending':list(a.end),'requested':a.events[-1]['growth']})
print(json.dumps(rows,indent=2))
