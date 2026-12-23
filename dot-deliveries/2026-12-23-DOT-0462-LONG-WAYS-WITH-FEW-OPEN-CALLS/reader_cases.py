"""Generate or count four fresh page-only reader programs; no numeric predictions in definitions."""
import pathlib,json,sys
q=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(next((q/'inputs/dot-deliveries').glob('*0435*'))))
import checker as S
def make(which):
 p=S.Program('a4-pair');x,a=S.V('x'),S.V('a')
 if which=='A':
  p.d('go','x a',S.Eq(x,S.L(0),a,S.C('go',S.Sub(x,S.L(1)),S.Add(a,S.L(1)))))
  p.d('entrypoint','x',S.C('go',x,S.L(0)))
 if which=='B':
  p.d('go','x',S.Eq(x,S.L(0),S.L(0),S.Add(S.C('go',S.Sub(x,S.L(1))),S.L(1))))
  p.d('entrypoint','x',S.C('go',x))
 if which=='C':
  p.d('h','x',S.Add(x,S.L(1)));p.d('g','x',S.C('h',x))
  p.d('entrypoint','x',S.C('g',x))
 if which=='D':
  p.d('g','x',S.Eq(x,S.L(0),S.L(0),S.C('h',S.Sub(x,S.L(1)))))
  p.d('h','x',S.Eq(x,S.L(0),S.L(0),S.C('g',S.Sub(x,S.L(1)))))
  p.d('entrypoint','x',S.C('g',x))
 return p.document(5,'reader'+which)
if __name__=='__main__':
 out=pathlib.Path(__file__).resolve().parent/'generated'
 for name in 'ABCD':
  (out/f'reader{name}.json').write_bytes(S.enc(make(name)))
