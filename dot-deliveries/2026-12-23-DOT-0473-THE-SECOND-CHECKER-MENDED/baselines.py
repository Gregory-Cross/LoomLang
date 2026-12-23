import pathlib,json,copy,sys,hashlib
Q=pathlib.Path(__file__).resolve().parent.parent;I=Q/'inputs';G=Q/'blind-goods'
for f in json.loads((Q/'public-inputs.json').read_text())['files']:
 b=(I/f['path']).read_bytes();assert hashlib.sha256(b).hexdigest()==f['sha256'] and len(b)==f['bytes']
sys.path.insert(0,str(I/'compiler/m2/machine'))
import a1_emit
def base(name,defs,pool=None,decl=(),value='v'):
 return dict(batch='DOT473',start=name,context=dict(admission='A0',admission_map='M0',build='B0',descriptors=dict(canonical='K0',hash='H0',profile='a3b-pair'),export='b',program='P'+name,schedule='no-external-interruption',scope='serial-root'),declarations=[list(x) for x in decl],grant=dict(W=100000,C=100000),offered=['h0'],pool=pool or {'zero':0,'one':1,'v':3,'five':5},builtin_pool=[],selection=['d','entry',1],admissions={'h0':value},program=dict(entry='d',definitions=defs))
def tr(params,root,**sites):return dict(parameters=params,root=root,sites=sites)
docs=[
 base('self',{'d':tr(['p'],'r',r=['case_of','cmp','order',[[2,'again']],'z'],cmp=['prim','compare',['x','zero']],x=['local','d.p'],zero=['literal','zero'],again=['call','d',['k']],k=['literal','zero'],z=['local','d.p'])}),
 base('cross',{'d':tr(['p'],'r',r=['call','f',['a','b']],a=['local','d.p'],b=['literal','one']),'f':tr(['x','y'],'r',r=['case_of','cmp','order',[[2,'again']],'end'],cmp=['prim','compare',['a','b']],a=['local','f.x'],b=['local','f.y'],again=['call','f',['m','n']],m=['local','f.y'],n=['local','f.x'],end=['local','f.x'])}),
 base('deep',{'d':tr(['p'],'r',r=['call','f',['a']],a=['local','d.p']),'f':tr(['n'],'r',r=['case_of','cmp','order',[[2,'sum']],'z'],cmp=['prim','compare',['x','zero']],x=['local','f.n'],zero=['literal','zero'],sum=['prim','add',['a','c']],a=['local','f.n'],c=['call','f',['minus']],minus=['prim','sub',['b','one']],b=['local','f.n'],one=['literal','one'],z=['literal','zero'])}),
 base('shared',{'d':tr(['p'],'z',z=['let','x','r'],x=['prim','add',['a','b']],a=['local','d.p'],b=['literal','one'],r=['prim','add',['s','s']],s=['local','d.z'])}),
 base('rules',{'d':tr(['p'],'r',r=['call','f',['a']],a=['case','tag',1,'arg'],arg=['local','d.p']),'f':dict(parameters=['n'],rules=[dict(patterns=[['con','tag',0,[['var','x']]]],body='z'),dict(patterns=[['var','x']],body='v')],sites={'z':['literal','zero'],'v':['literal','one']})},decl=[('tag',2)])
]
for d in docs:
 try:b=a1_emit.written(d);c,_=a1_emit.emit(b,'production')
 except Exception as e:print('blocked',d['start'],str(e));continue
 (G/(d['start']+'.json')).write_bytes(b);(G/(d['start']+'.c')).write_bytes(c);print(d['start'],hashlib.sha256(c).hexdigest())
