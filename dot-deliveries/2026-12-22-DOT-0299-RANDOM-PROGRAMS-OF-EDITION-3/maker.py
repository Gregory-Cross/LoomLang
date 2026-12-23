"""Ordinary bounded E3 candidate data; no external process or runtime invocation."""
import argparse, hashlib, json, random
HASH='e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e'
FEATURES=('literal','local','let','tuple','empty-tuple','case','equal-formation','add','add-wrong','sub','sub-wrong','compare-same','compare-different','compare-wrong','length','length-wrong','get-in','get-out','get-wrong','analysis-arm','analysis-else','analysis-out','call','rule-first','rule-multi-test','self-tail','long-natural','repeat-prim','rule-empty-payload','rule-nested-pattern','rule-no-match')
ENDS=('return','work','construction','both','unmatched','before-quote','hold','commit','pre-entry')
WEIGHTS=(80,3,3,3,3,2,2,2,2)
def wire(d):
    return (json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode()
class Build:
    def __init__(self,seed):
        self.r=random.Random(int.from_bytes(hashlib.sha256(str(seed).encode()).digest(),'big'))
        self.pool={'empty':['tuple',[]],'none':['case','option',2,0,'empty']}
        self.defs={};self.n=0
    def lit(self,d,k):
        for name,val in self.pool.items():
            if (type(val) is int and val==k) or (isinstance(val,list) and val[0]=='natural' and int(val[2][::-1],2)==k):return self.site(d,['literal',name])
        name='v'+str(len(self.pool));self.pool[name]=k if k.bit_length()<=64 else ['natural',k.bit_length(),bin(k)[2:][::-1]];return self.site(d,['literal',name])
    def site(self,d,node):
        self.n+=1; s='s'+str(self.n);self.defs[d]['sites'][s]=node;return s
    def defn(self,d,pars):
        self.defs[d]={'parameters':pars,'sites':{}}
    def motif(self,d,f):
        S=lambda node:self.site(d,node); L=lambda k:self.lit(d,k); N=lambda:self.r.randrange(1,12)
        T=lambda *ss:S(['tuple',list(ss)])
        C=lambda j,v:S(['case','c',j,v])
        if f=='literal':return L(N())
        if f=='local':return S(['local',d+'.p'])
        if f=='long-natural':return L((1<<70)+N())
        if f=='let':
            a=L(N()); self.n+=1; l='s'+str(self.n); b=S(['local',d+'.'+l]);self.defs[d]['sites'][l]=['let',a,b];return l
        if f=='tuple':return T(L(3),L(8),L(2))
        if f=='empty-tuple':return T()
        if f=='case':return C(self.r.randrange(2),L(N()))
        if f=='equal-formation':return T(C(0,L(3)),C(0,L(3)))
        if f in ('add','sub','compare-same','compare-different','repeat-prim'):
            if f=='compare-same': x,y=self.r.choice([(4,5),(5,4),(4,4)]);a,b=L(x),L(y);op='compare'
            elif f=='compare-different':x,y=self.r.choice([(2,8),(8,2)]);a,b=L(x),L(y);op='compare'
            elif f=='repeat-prim':a=L(N());b=a;op='add'
            else:a,b=L(N()),L(N());op=f
            return S(['prim',op,[a,b]])
        if f.endswith('-wrong') and f.split('-')[0] in ('add','sub','compare'):
            return S(['prim',f.split('-')[0],[T(),L(N())]])
        if f=='length':return S(['length',T(L(2),L(2)) if self.r.randrange(2) else T()])
        if f=='length-wrong':return S(['length',L(3)])
        if f=='get-in': return S(['get',T(L(3),L(8)),L(1)])
        if f=='get-out':return S(['get',T() if self.r.randrange(2) else T(L(3)),L(self.r.choice([1,20]))])
        if f=='get-wrong':return S(['get',L(3),L(0)])
        if f.startswith('analysis'):
            subject=(L(2) if self.r.randrange(2) else S(['literal','none'])) if f=='analysis-out' else C(self.r.randrange(2) if f=='analysis-arm' else 0,L(7))
            # arms deliberately written in order 1,0
            self.n+=1; a='s'+str(self.n)
            one=L(3)
            if f=='analysis-else': branches=[[1,one]];other=L(9)
            else:branches=[[1,one],[0,S(['local',d+'.'+a+'.b1'])]];other=None
            self.defs[d]['sites'][a]=['case_of',subject,'c',branches,other]
            return a
        g='f'+str(len(self.defs))
        if f=='call':
            self.defn(g,['p','q','r']); self.defs[g]['root']=self.site(g,['local',g+'.q']);return S(['call',g,[L(N()),L(N()),L(N())]])
        if f=='self-tail':
            self.defn(g,['p'])
            p=self.site(g,['local',g+'.r0.x']); c=self.site(g,['case','c',1,p]); r=self.site(g,['call',g,[c]])
            b=self.site(g,['local',g+'.r1.x'])
            self.defs[g]['rules']=[{'patterns':[['con','c',0,[['var','x']]]],'body':r},{'patterns':[['con','c',1,[['var','x']]]],'body':b}]
            return S(['call',g,[C(0,L(6))]])
        if f=='rule-multi-test':
            self.defn(g,['a','b']); a=self.lit(g,3); b=self.site(g,['local',g+'.r1.y'])
            self.defs[g]['rules']=[{'patterns':[['var','x'],['con','c',1,[]]],'body':a},{'patterns':[['var','x'],['var','y']],'body':b}]
            return S(['call',g,[L(3),L(8)]])
        self.defn(g,['p'])
        if f=='rule-first':
            p=self.lit(g,3);q=self.lit(g,8)
            self.defs[g]['rules']=[{'patterns':[['var','x']],'body':p},{'patterns':[['con','c',0,[['var','y']]]],'body':q}]
            return S(['call',g,[C(0,L(2))]])
        if f=='rule-empty-payload':
            p=self.lit(g,3)
            self.defs[g]['rules']=[{'patterns':[['con','c',0,[]]],'body':p}]
            return S(['call',g,[C(0,T())]])
        if f=='rule-nested-pattern':
            p=self.site(g,['local',g+'.r0.x'])
            self.defs[g]['rules']=[{'patterns':[['con','c',0,[['con','c',1,[['var','x']]]]]],'body':p}]
            return S(['call',g,[C(0,C(1,L(2))) ]])
        if f=='rule-no-match':
            p=self.lit(g,3);self.defs[g]['rules']=[{'patterns':[['con','c',1,[]]],'body':p}]
            return S(['call',g,[L(3)]])
        raise ValueError(f)
def funded(seed,targets=(),ending=None,weights=WEIGHTS):
    b=Build(seed);b.defn('main',['p']);e=ending or b.r.choices(ENDS,weights=weights)[0]
    if any(f not in FEATURES for f in targets):raise ValueError('unknown target')
    if 'rule-no-match' in targets and targets[-1]!='rule-no-match':raise ValueError('no-match must be final')
    motifs=list(targets) or b.r.choices(FEATURES[:-1],k=b.r.randrange(1,4))
    if e=='unmatched' and 'rule-no-match' not in motifs:motifs.append('rule-no-match')
    roots=[b.motif('main',f) for f in motifs]
    b.defs['main']['root']=roots[0] if len(roots)==1 else b.site('main',['tuple',roots])
    # Intern the initial natural; never create duplicate catalogue content.
    input_ref=next((k for k,v in b.pool.items() if type(v) is int and v==1),None)
    if input_ref is None:input_ref='input';b.pool[input_ref]=1
    profile='a3b-pair' if any(f.startswith(('analysis','rule','self-tail')) for f in motifs) else b.r.choice(['a3a-pair','a3b-pair'])
    d={'batch':'dot0299','start':'seed'+str(seed),'context':{'admission':'candidate','admission_map':'candidate-map','build':'paper-not-installed','descriptors':{'canonical':'E3','hash':HASH,'profile':profile},'export':'b','program':'candidate-'+str(seed),'schedule':'no-external-interruption','scope':'serial-root'},'pool':b.pool,'admissions':{'h':input_ref},'offered':['h'],'grant':{'W':100000,'C':10000},'declarations':{'c':2},'program':{'entry':'main','definitions':b.defs},'selection':['main','entry',1],'builtin_pool':['empty','none']}
    return d,e
def make(seed,targets=(),ending=None,weights=WEIGHTS):
    from model import run
    d,e=funded(seed,targets,ending,weights); initial=run(d)
    events=initial['events']
    eligible=[x for x in events if x['site']!=['main','entry']]
    if e in ('construction','both'):eligible=[x for x in eligible if x['c']>0 and (e!='both' or x['row'] not in ('add.natural','sub.natural'))]
    if eligible:
        x=eligible[-1]; w,c=x['prefix']
        if e=='work': d['grant']['W']=w+x['w']-1
        if e=='construction': d['grant']['C']=c+x['c']-1
        if e=='both': d['grant']={'W':w+x['w']-1,'C':c+x['c']-1}
        if e in ('before-quote','hold','commit'):d['context']['schedule']={'selection':x['site']+[x['visit']],'after':e,'cause':'model-test'}
    if e=='pre-entry':
        if seed%2:del d['grant']['W']
        else:d['admissions'].clear()
    return d,e
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('seed',type=int);p.add_argument('--feature',action='append',default=[]);p.add_argument('--ending',choices=ENDS);p.add_argument('--weights',nargs=9,type=int,default=WEIGHTS)
    a=p.parse_args()
    if len(a.feature)>2 or any(w<0 for w in a.weights) or not sum(a.weights):p.error('choose up to 2 motifs, nonnegative weights with positive total')
    import sys
    d,_=make(a.seed,a.feature,a.ending,a.weights);sys.stdout.buffer.write(wire(d))
