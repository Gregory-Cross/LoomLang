"""Two complete legal E3 programs + independent inputs. Simple Python writer from bound cloud source."""
from replay import *
P,L,SAME,NEXT=G.P,G.L,G.SAME,G.NEXT
GET=lambda t,i:('get',t,i)
SUM=[G.define('main',['x'],('call','walk',L('zero'),L('zero'),P('x'),('length',P('x')))),
     G.define('walk',['i','s','t','n'],SAME(P('i'),P('n'),P('s'),('call','walk',NEXT('i'),('add',P('s'),GET(P('t'),P('i'))),P('t'),P('n'))))]
A,B=GET(P('x'),L('zero')),GET(P('x'),L('one'))
EQUAL=[G.define('main',['x'],('let','a',A,('let','b',B,SAME(('length',P('a')),('length',P('b')),('call','walk',L('zero'),P('a'),P('b'),('length',P('a'))),L('no'))))),
       G.define('walk',['i','a','b','n'],SAME(P('i'),P('n'),L('yes'),SAME(GET(P('a'),P('i')),GET(P('b'),P('i')),('call','walk',NEXT('i'),P('a'),P('b'),P('n')),L('no'))))]
def make(kind,n):
    t=tuple(i%13 for i in range(n))
    if kind=='sum': return G.start('sum'+str(n),SUM,t,grant=2000000),sum(t)
    if kind=='equal': return G.start('equal'+str(n),EQUAL,(t,t),grant=2000000),'truth.1(⟨⟩)'
    u=(*t[:-1],t[-1]+1) if t else (0,)
    return G.start('last-diff'+str(n),EQUAL,(t,u),grant=2000000),'truth.0(⟨⟩)'
if __name__=='__main__':
    for kind in ('sum','equal','last-diff'):
        for n in (10,2000):
            j,expect=make(kind,n)
            if kind=='last-diff' and n==2000:continue
            path=Q/'delivery/examples'/f'{kind}-{n}.json'
            path.parent.mkdir(exist_ok=True)
            path.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
            print(json.dumps(dict(name=path.name,**runraw(path.read_bytes(),expect)),ensure_ascii=False),flush=True)
