"""Separate P13 ordinary-kind (code.0) packed candidate; no proof claim."""
from programs import *
d=base()+[
 ('rowsValid',['G','m','i','lim'],B(lt('i','m'),B(lt(G('G','i'),'lim'),C('rowsValid','G','m',i1('i'),'lim'),NO),YES)),
 ('pop',['v','a'],B(eq('v',0),'a',C('pop',sr('v',1),add('a',bm('v',1))))),
 ('xorFold',['G','m','w','i','a'],
   B(lt('i','m'),T('next',B(eq(bm('w',1),1),xm('a',G('G','i')),'a'),
      C('xorFold','G','m',sr('w',1),i1('i'),'next')),'a')),
 ('pairs',['W','y','p','k','d'],
   B(lt('k','p'),T('z',xm(G('W','k'),'y'),
      B(eq(G('W',add('p','k')),'z'),B(eq('z',0),C('pairs','W','y','p',i1('k'),'d'),
         B(le('d',C('pop','z',0)),C('pairs','W','y','p',i1('k'),'d'),NO)),NO)),YES)),
 ('blocks',['W','G','m','j','p','d'],
   B(lt('j','m'),B(C('pairs','W',G('G','j'),'p',0,'d'),C('blocks','W','G','m',i1('j'),add('p','p'),'d'),NO),YES)),
 ('main',['p'],
   B(eq(L('p'),6),
      T('n',G('p',0),T('G',G('p',1),T('d',G('p',2),T('mode',G('p',3),T('wit',G('p',4),T('W',G('p',5),
      T('m',L('G'),all_([le(0,'n'),le(0,'m'),lt(0,'d'),eq('mode',0),eq(L('wit'),2),
       eq(L('W'),sh(1,'m')),C('rowsValid','G','m',0,sh(1,'n')),eq(G('W',0),0)],
      T('sel',G('wit',0),T('x',G('wit',1),
       all_([lt('sel',sh(1,'m')),lt('x',sh(1,'n')),
        eq(C('xorFold','G','m','sel',0,0),'x'),eq(C('pop','x',0),'d'),C('blocks','W','G','m',0,1,'d')],SAT))))))))))),NO))]
def gen():
 # compiler numbers 5/6 needed; extend DSL graph local static numbers via substitute
 # modify source graph generator to include 0..6 in existing number map (pure deterministic)
 import inspect
 src=inspect.getsource(graph).replace("'four':4,","'four':4,'five':5,'six':6,").replace("4:'four'}","4:'four',5:'five',6:'six'}")
 loc={};exec(src,{},loc)
 p=loc['graph'](d);p['declarations']=[['code',4]];p['pool']['sat']=['case','code',4,0,'empty'];p['pool']['unsat']=['case','code',4,1,'empty']
 return p
if __name__=='__main__':
 p=ROOT/'p13packed-e4.json';p.write_text(json.dumps(gen(),indent=2)+'\n')
