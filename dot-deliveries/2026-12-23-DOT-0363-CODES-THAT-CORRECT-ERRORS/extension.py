"""Separate mode4: linear parity extension lower-bound composition (base checker unchanged)."""
import checker as base
from checker import v,at,f,gates,let,lets,inc,shape,eq,lt,natok,z,one,two,three,four,five,six,T,F,tag,choose,loop,length,get
import copy
old=copy.copy(base.D)
def fn(name,args,body):base.D[name]=(args.split(),body)
step=gates([eq(at('X',v('i')),at('G',v('i')))],f('extPrefix',v('G'),v('X'),v('n'),inc(v('i'))))
fn('extPrefix','G X n i',loop(v('i'),v('n'),step,eq(at('X',v('n')),f('residue',v('G'),v('n'),two,z,z))))
rowstep=gates([f('extPrefix',at('G',v('j')),at('X',v('j')),v('n'),z)],f('extRows',v('G'),v('X'),v('n'),v('m'),inc(v('j'))))
fn('extRows','G X n m j',loop(v('j'),v('m'),rowstep))
good=choose(f('strong',v('X'),inc(v('n')),v('m'),inc(v('d')),v('lower')),'code',('b0',F),('b1',F),('b2',tag(4)),('b3',F),('b4',F))
eproof=gates([f('matrix',v('X'),v('m'),inc(v('n'))),f('extRows',v('G'),v('X'),v('n'),v('m'),z)],good)
fn('extCheck','G n m d ev',gates([shape(v('ev'),two)],lets([('X',at('ev',z)),('lower',at('ev',one))],eproof)))
normal=gates([lt(z,v('d'))],let('w',f('wordProof',v('G'),v('m'),v('n'),v('witness')),gates([eq(v('w'),v('d'))],f('extCheck',v('G'),v('n'),v('m'),v('d'),v('ev')))))
root=gates([natok(v('n')),natok(v('m')),natok(v('d')),eq(v('mode'),four),f('matrix',v('G'),v('m'),v('n'))],normal)
fn('check','input',gates([shape(v('input'),six)],lets([('n',at('input',z)),('G',at('input',one)),('d',at('input',two)),('mode',at('input',three)),('witness',at('input',four)),('ev',at('input',five)),('m',length(v('G')))],root)))
PROGRAM=base.compile_program();base.D.clear();base.D.update(old)
def document(obj,key,grant):
 d=base.document(obj,key,grant);d['program']=PROGRAM;d['declarations']=[['code',5]];d['context']['program']='binary-code-parity-extension';d['batch']='DOT0363-X'
 return d
if __name__=='__main__':
 from pathlib import Path
 Path(__file__).with_name('PROGRAM-extension.json').write_bytes(base.encode(PROGRAM))
