from drawer import body,NAMES
import json
def term(t):
 if type(t)==int:return f'(.nat {t})'
 if t[0]=='tuple':return '(.tuple ['+', '.join(term(v) for v in t[1:])+'])'
 if t[0]=='case':return f'(.case ⟨"{t[1]}", {t[2]}⟩ {t[3]} {term(t[4])})'
 raise ValueError(t)
def ast(k):
 i=0
 def go(t,e):
  nonlocal i
  s=f'⟨name, "s{i}"⟩';i+=1;o=t[0]
  if o=='local':return f'(.loc {s} {e.index(t[1])})'
  if o=='literal':return f'(.lit {s} {term(t[1])})'
  if o=='prim':return f'(.prim {s} .{("band" if t[1]=="and" else t[1])} {go(t[2],e)} {go(t[3],e)})'
  if o=='get':return f'(.get {s} {go(t[1],e)} {go(t[2],e)})'
  if o=='case':return f'(.cas {s} ⟨"option",2⟩ 1 {go(t[3],e)})'
  if o=='case_of':
   x=go(t[1],e);a=', '.join(f'({j}, {go(v,["__payload"]+e)})' for j,v in t[3]);b=go(t[4],e)
   return f'(.caseOf {s} {x} ⟨"order",3⟩ [{a}] (some {b}))'
  raise ValueError(t)
 return go(body(k),['x'] if k=='mask' else ['x','y'])
print('import Shelf4.Meaning\nnamespace LoomE4.Drawer613\nset_option maxRecDepth 10000\nset_option maxHeartbeats 10000000\ndef yes (x:Nat):Value := .case ⟨"option",2⟩ 1 (.nat x)')
for k in NAMES:
 print(f'def body_{k} (name:String):Expr := {ast(k)}')
 print(f'def def_{k} (name:String):Def := ⟨name,{1 if k=="mask" else 2},.plain (body_{k} name)⟩')
print('end LoomE4.Drawer613')
