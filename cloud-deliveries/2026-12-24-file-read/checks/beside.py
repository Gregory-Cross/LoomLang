"""The Lean reader beside page.py. beside.py DUMP FILES...: DUMP is the output of dump.lean for these files, one line each.
A document that both take must have one meaning: program with every site, operand, scope and position, input, allowance, declarations, schedule."""
import sys,json,collections; import page
def val(v): return v if type(v) is int else ['tuple']+[val(x) for x in v[1:]] if v[0]=='tuple' else ['case',v[1].decode(),v[2],v[3],val(v[4])]
def form(m):
    names=list(m['program']); ch={}
    for n,c in [(b'option',2),(b'order',3),(b'truth',2)]+m['declarations']: ch.setdefault(n,[]).append([n.decode(),c])
    def c1(n): return ch[n][0] if len(ch.get(n,[]))==1 else ['?',n.decode()]
    def ex(e,sc):
        f,s=e[0],e[1].decode(); o=[f,s]
        if f=='local': return o+[sc.index(e[2])]
        if f=='literal': return o+[val(e[2])]
        if f=='call': return o+[names.index(e[2]),[ex(a,sc) for a in e[3:]]]
        if f=='let': return o+[ex(e[2],sc),ex(e[3],[('let',e[1].split(b'.',1)[1])]+sc)]
        if f=='tuple': return o+[[ex(a,sc) for a in e[2:]]]
        if f=='case': return o+[c1(e[2]),e[3],ex(e[4],sc)]
        if f=='case_of': return o+[ex(e[2],sc),c1(e[3]),[[j,ex(b,[('branch',e[1].split(b'.',1)[1],i)]+sc)] for i,(j,b) in enumerate(e[4])],e[5] and ex(e[5],sc)]
        if f=='prim': return o+[e[2],ex(e[3],sc),ex(e[4],sc)]
        return o+[ex(a,sc) for a in e[2:]]
    def pat(p): return 'var' if p[0]=='var' else [c1(p[1]),p[2]]+([pat(p[3])] if p[3] else [])
    ds=[]
    for n,(ps,b) in m['program'].items():
        if b[0]=='root': r=ex(b[1],[('param',p) for p in ps])
        else: r=['rules']+[[[pat(p) for p in pt],ex(e,[('rule',i,v) for p in pt for v in page.pvars(p)])] for i,(pt,e) in enumerate(b[1])]
        ds.append([n.decode(),len(ps),r])
    s=m['schedule']; s=s and [s[0][0].decode()+'.'+s[0][1].decode(),s[0][2],s[1].decode(),s[2].decode()]
    return ['start',[[n.decode(),c] for n,c in m['declarations']],ds,names.index(m['entry']),None if m['input'] is None else val(m['input']),m['W'],m['C'],s]
def one(f,line):
    try: mine=page.says(open(f,'rb').read())
    except page.Bad as e: mine=None; why=str(e)
    r=json.loads(line)
    if mine is None: return ('both refuse' if r[0]=='refused' else 'LEAN TAKES, page.py '+why)
    if r[0]=='refused': return 'PAGE.PY TAKES, Lean '+r[1]
    if r[0]!='start': return r[0]
    return 'one meaning' if form(mine)==r else 'TWO MEANINGS'
if __name__=='__main__':
    sys.setrecursionlimit(100000); c=collections.Counter(); show=0
    fs=open(sys.argv[2]).read().split(); ls=open(sys.argv[1],encoding='utf-8').read().split('\n')[:-1]
    if len(fs)!=len(ls): sys.exit('%d files, %d lines'%(len(fs),len(ls)))
    for f,l in zip(fs,ls):
        w=one(f,l); c[w]+=1
        if w[:2] in ('LE','PA','TW') and show<40: show+=1; print(f.split('/')[-1],w)
    for k,v in sorted(c.items()): print(v,k)
