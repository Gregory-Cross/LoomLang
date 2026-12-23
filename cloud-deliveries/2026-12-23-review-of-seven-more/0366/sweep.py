"""Own names in every role. usage: sweep.py single|homonym|random OUT.jsonl [AUTHOR_NAMES.json]"""
import sys,re,random,collections,json
from shapes import *
OWN=('| |  lead|trail |/|~|~0|~1|a/b|%s|%d|%n|\x7f|\x85|\xa0|\u2028|\ufeff|\ufeffa|\u200b|\u202e|é|e\u0301|а|a|A|K|\u212a|ⅷ|Ω|\u2126|;|:|[|]|{|}|\'|`|\u2329|\u3008|\uff0e|\uffff|\U00010000|\U0010ffff|'
 '0|1|00|-1|1e3|7|9|nat:0|nat:7|true|false|null|r0|r1|b0|b1|b10|x|y|turn|result|entry|body|top|n0|d0|p0|ch0|kind|site|definition|occurrence|visit|activation|binder|reference|start|batch|observer|ordinary|linked-exact|W|C|e|none|h|'
 'axis|work|construction|stop|failure|held|payload|arguments|choice|count|alternative|choices|head_coverage|all-variable-head|coverage-unestablished|unmatched-call|formed|builtin|canonical|natural-zero|empty-tuple|option|order|truth|tuple|case|local|literal|call|let|case_of|prim|get|length|add|sub|compare|var|con|'
 '__proto__|constructor|toString|hasOwnProperty|__class__|a3b-pair|b|no-external-interruption|serial-root|before-quote|hold|commit|formed,1|builtin,none|canonical,natural-zero|(|)|,|.|..|a.b|.b0|r0.b0|d.a|⟨|⟩|⟨⟩|option.0|option.0(⟨⟩)|7.0|start_context|projection|public-projection|private-event|private-structure|pre-entry|FullHold|Release|nul\u0000|tab\t|q"q|b\\n').split('|')
OWN=list(dict.fromkeys(OWN))
BAD=lambda n:any(ord(c)<32 or c in '"\\' for c in n)
def verdict(role,n):
    """the outcome class my reading of the pages gives; None = depends on nothing: a record like the neutral one"""
    if BAD(n): return 'tool-error'
    if role in 'edgpqsv' and (n=='' or '.' in n): return 'tool-error'
    if role in 'pqs' and n=='entry': return 'tool-error'
    if role=='c' and re.search('[.(),⟨⟩]',n): return 'tool-error'
    if role=='c' and n in('option','order','truth'): return 'pre-entry-or-error'
    return None
SH={k:enc(d) for k,d in shapes().items()}
NEU={(k,o):run_raw(b,o)[1] for k,b in SH.items() for o in OBS}
CNT=collections.Counter()
def trial(shape,m,want,tag,out,key='R/x'):
    raw=enc(subst(json.loads(SH[shape]),m))
    for o in OBS:
        c,so,se=run_raw(raw,o,key=json.loads(raw)['batch']+'/'+json.loads(raw)['start'] if not any('\0' in v for v in m.values()) else 'R/x')
        k=kind(c,so,se)
        if want=='tool-error': v='refused' if k=='tool-error' and not so else 'BAD'
        elif want: v='refused' if k in('pre-entry','tool-error') else 'BAD'
        else:
            v='equal' if c==0 and not se and so==expected(NEU[shape,o],m) else 'BAD'
        CNT[tag,shape,v,k]+=1
        if v=='BAD':
            print('BAD',tag,shape,o,{a:b[:30] for a,b in m.items()},k,se[:300].decode(),flush=True)
            out.write(dump({'shape':shape,'observer':o,'m':m,'kind':k,'stderr':se.decode()[:300]})+'\n')
def single(out):
    ms=['e','d','g','p','q','q1','s','s1','s31','s36','s6','v','v1','c','c1','l','l1','l2','l3','l5','l7','h','b','i','x','x1','x2','x3','x4','x5']
    for n in OWN:
        for r in ms:
            mk='zQ%s%sQz'%(r[0],r[1:] or '0'); trial('wide',{mk:n},verdict(r[0],n),'single '+r[0],out)
        trial('host',{M('u'):n},verdict('u',n),'single u',out)
def homonym(out,names):
    A=lambda n:dict.fromkeys([F,Q,V0,S[1],C,L['zero'],H,M('b'),M('i'),*[M('x',j) for j in range(6)],M('u')],n)
    B=lambda n:dict.fromkeys([E,P,V1,S[31],S[36],K,L['c1'],H,M('u'),M('x',5)],n)
    for n in names:
        for lab,f in(('A',A),('B',B)):
            m=f(n)
            for mk in list(m):       # leave neutral where this one role may not have the name
                if verdict(mk[2],n): m.pop(mk)
            for sh in(('wide','unmatched','cut','host','pre-path','pre-handle') if n in OWN else ('unmatched','cut','pre-path')):
                trial(sh,m,None,'homonym '+lab,out)
def rnd(out,N=4000,seed=366):
    R=random.Random(seed); pool=['r0','r1','b0','x','y','entry','formed','none','e','0','7','é','e\u0301','','a.b','option ','kind','site','choices','builtin','~1','%s','\u2028','Ω','\u2126','(a','⟨','interned','start_context','null']
    neu=re.compile('zQ.0Qz')
    for t in range(N):
        m={}
        ok=[x for x in pool if x]
        def draw(marks,role,frac):
            avail=[x for x in pool if R.random()<.03 or not verdict(role,x)]
            R.shuffle(avail)
            for mk in marks:
                if avail and R.random()<frac: m[mk]=avail.pop()
        draw([E,F,G],'d',.8); draw([P],'p',.6); draw([Q,Y],'q',.5); draw([V0],'v',.8); draw([V1],'v',.8); draw([C,K],'c',.8)
        draw(list(L.values()),'l',.7); draw([H],'h',.8); draw([M('b'),M('i')],'b',.5); draw([M('x',j) for j in range(6)],'x',.5); draw([M('u')],'u',.8)
        # sites: three separate domains
        for dom in([S[j] for j in range(23)],S[30:36],S[36:40]): draw(dom,'s',.25 if len(dom)>6 else .5)
        g=lambda x:m.get(x,x); want=None
        if any(verdict(k[2],v) for k,v in m.items()): want='tool-error'
        inE={g(S[j]) for j in range(23)}; inF={g(x) for x in S[30:36]}; inG={g(x) for x in S[36:40]}
        if g(P) in inE or g(Q) in inF or g(Q) in inG or g(Y) in inG: want='tool-error'
        if g(S[31])=='r1' and g(V1)=='b0': want='tool-error'
        trial(R.choice(['wide','unmatched','cut','host']),m,want,'random',out)
if __name__=='__main__':
    out=open(sys.argv[2],'w')
    if sys.argv[1]=='single': single(out)
    elif sys.argv[1]=='random': rnd(out)
    else:
        src=''.join(open('/home/user/LoomLang/reference/ocaml/src/'+f+'.ml').read() for f in('program','core','driver','json','json_in'))
        lit=[x for x in dict.fromkeys(re.findall(r'"((?:[^"\\\n]|\\.)*)"',src)) if '\\' not in x and len(x)<60]
        old=json.load(open(sys.argv[3])) if len(sys.argv)>3 else []
        names=list(dict.fromkeys(OWN+lit)); names=[n for n in names if not BAD(n)]
        print('names',len(names),'of them on the author\'s list',len(set(names)&set(old)))
        homonym(out,names)
    for k,v in sorted(CNT.items()): print(*k,v)
    print('runs',sum(CNT.values()),'BAD',sum(v for k,v in CNT.items() if k[2]=='BAD'))
