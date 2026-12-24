"""Produce E4-only patch from the exact old E4 text and E3 borrowed blocks.
Only recursive bodies change; existing document order, errors and nonrecursive functions retained."""
import pathlib,sys,re,difflib
src=pathlib.Path(sys.argv[1]); e3=(src/'E3/LoomE3/Decode.lean').read_text(); e4=(src/'E4/LoomE4/Decode.lean').read_text()
def part(a,b): return e3[e3.index(a):e3.index(b,e3.index(a))]
def dofuel(block,name,signature,wrapper,zero):
 """Structural Nat recursion through an explicit fuel variable on each recursive descent."""
 i=block.index(' := do')
 header,body=block[:i],block[i+6:]
 # move the previous body into a lambda-free Nat match (two extra spaces)
 body=re.sub(r'\b'+name+r'\b',name+'Fuel fuel',body)
 return signature+'\n  | 0, '+zero+'\n  | fuel + 1, '+wrapper+' => do'+''.join('\n  '+l if l else '\n' for l in body.split('\n')[1:])
def recursive(body,name,args,signature,zero,wrap):
 """Keeps existing function body text, only inserts fuel match and replaces recursive calls."""
 i=body.index(' := do'); old=body[i+6:].strip('\n')
 old=re.sub(r'\b'+name+r'\b',name+'Fuel fuel',old)
 # Preserve recursive call body indentation. Existing block starts newline with two spaces.
 return signature+'\n  | 0, '+zero+'\n  | fuel + 1, '+args+' => do\n'+''.join('  '+l+'\n' for l in old.splitlines())+'\n'+wrap+'\n\n'
# parser: exact mutually recursive source, new leading fuel argument, same next token consumption.
p=part('mutual\n/-- One value','def read (text')
p=p.replace('partial def readValue (room : Nat) (cs : List Char) : Except String (J × List Char) :=\n','def readValueFuel : Nat → Nat → List Char → Except String (J × List Char)\n  | 0, _, _ => .error "document: internal reader fuel"\n  | fuel + 1, room, cs =>\n')
# indent match block under new branch, replace recursive calls in all bodies
a=p.index('  | fuel + 1, room, cs =>\n')+len('  | fuel + 1, room, cs =>\n')
b=p.index('\npartial def readItems',a)
p=p[:a]+''.join('  '+l+'\n' for l in p[a:b].splitlines())+p[b:]
p=p.replace('partial def readItems (room : Nat) (acc : List J) (cs : List Char) : Except String (J × List Char) := do\n','def readItemsFuel : Nat → Nat → List J → List Char → Except String (J × List Char)\n  | 0, _, _, _ => .error "document: internal reader fuel"\n  | fuel + 1, room, acc, cs => do\n')
a=p.index('  | fuel + 1, room, acc, cs => do\n')+len('  | fuel + 1, room, acc, cs => do\n');b=p.index('\npartial def readMembers',a)
p=p[:a]+''.join('  '+l+'\n' for l in p[a:b].splitlines())+p[b:]
p=p.replace('partial def readMembers (room : Nat) (acc : List (String × J)) (cs : List Char) :\n    Except String (J × List Char) := do\n','def readMembersFuel : Nat → Nat → List (String × J) → List Char → Except String (J × List Char)\n  | 0, _, _, _ => .error "document: internal reader fuel"\n  | fuel + 1, room, acc, cs => do\n')
a=p.rindex('  | fuel + 1, room, acc, cs => do\n')+len('  | fuel + 1, room, acc, cs => do\n');b=p.index('\nend\n',a)
p=p[:a]+''.join('  '+l+'\n' for l in p[a:b].splitlines())+p[b:]
for n in ('readValue','readItems','readMembers'):p=re.sub(r'\b'+n+r'\b',n+'Fuel fuel',p)
p+='''-- A value step and the corresponding item/member step consume at least one character.
def readValue (room : Nat) (cs : List Char) : Except String (J × List Char) :=
  readValueFuel (2 * cs.length + 4) room cs
def readItems (room : Nat) (acc : List J) (cs : List Char) : Except String (J × List Char) :=
  readItemsFuel (2 * cs.length + 4) room acc cs
def readMembers (room : Nat) (acc : List (String × J)) (cs : List Char) : Except String (J × List Char) :=
  readMembersFuel (2 * cs.length + 4) room acc cs

'''
build=recursive(part('partial def build','/-- Equal content'),'build','pool, path, r',
 'def buildFuel : Nat → Pool → List String → String → StateT (List (String × Value)) R Value',
 '_, _, _ => bad "reader fuel invariant: pool"',
 '''def build (pool : Pool) (path : List String) (r : String) : StateT (List (String × Value)) R Value :=
  buildFuel (pool.length + 2) pool path r''')
root=recursive(part('partial def rootGrounds','/-- Grounds below a reserved root'),'rootGrounds','cx, r',
 'def rootGroundsFuel : Nat → Ctx → String → M Unit',
 '_, _ => bad "walk over the offered and literal roots too long"',
 '''def rootGrounds (cx : Ctx) (r : String) : M Unit :=
  rootGroundsFuel (walkBound + 2) cx r''')
reserved=recursive(part('partial def reservedGrounds','/-- The choice of a written tag'),'reservedGrounds','cx, r',
 'def reservedGroundsFuel : Nat → Ctx → String → StateT (List (String × List String)) R (List String)',
 '_, _ => bad "more reserved labels than the bound"',
 '''def reservedGrounds (cx : Ctx) (r : String) : StateT (List (String × List String)) R (List String) :=
  reservedGroundsFuel (walkBound + 2) cx r''')
i=e4.index('partial def expr (');j=e4.index('\nborrow ',i)
expr=e4[i:j].replace('partial def expr (cx','def exprStep (go : Ctx → DefDoc → List String → J → M Expr) (cx',1).replace('expr cx d','go cx d')
expr+='''
def exprFuel : Nat → Ctx → DefDoc → List String → J → M Expr
  | 0, _, _, _, _ => bad "reader fuel invariant: expression"
  | fuel + 1, cx, d, scope, at' => exprStep (exprFuel fuel) cx d scope at'

def expr (cx : Ctx) (d : DefDoc) (scope : List String) (at' : J) : M Expr :=
  exprFuel (d.sites.length + 2) cx d scope at'

'''
pattern=part('partial def pattern','def rule (').replace('partial def pattern (cx : Ctx)', 'def patternStep (go : Ctx → J → M (Pattern × List String)) (cx : Ctx)',1).replace('pattern cx p','go cx p')
pattern+='''
def patternFuel : Nat → Ctx → J → M (Pattern × List String)
  | 0, _, _ => bad "reader fuel invariant: pattern"
  | fuel + 1, cx, p => patternStep (patternFuel fuel) cx p

-- Compute only the unary constructor-pattern chain length; SizeOf is a proof
-- measure, not a runtime function. Every recursive pattern step consumes one.
def patternDepth : J → Nat
  | .arr [.str "con", .str _, .num _, .arr [p]] => patternDepth p + 1
  | _ => 1
termination_by p => sizeOf p
decreasing_by simp_wf; omega

def pattern (cx : Ctx) (p : J) : M (Pattern × List String) :=
  patternFuel (patternDepth p + 1) cx p

'''
cl=part('partial def closure','/-- SOURCE reference/ocaml/PROGRAM-INPUT.md:')
cl=cl.replace('partial def closure (pool : Pool) (seen : List String) (r : String) : List String :=\n','def closureFuel : Nat → Pool → List String → String → List String\n  | 0, _, seen, _ => seen -- unreachable in the admitted pool walk\n  | fuel + 1, pool, seen, r =>\n')
a=cl.index('  | fuel + 1, pool, seen, r =>\n')+len('  | fuel + 1, pool, seen, r =>\n')
cl=cl[:a]+''.join('  '+l+'\n' for l in cl[a:].splitlines()).replace('closure pool','closureFuel fuel pool')
cl+='''def closure (pool : Pool) (seen : List String) (r : String) : List String :=
  closureFuel (pool.length + 2) pool seen r

'''
result=e4[:i]+expr+e4[j:]
result=result.replace('borrow "E3/LoomE3/Decode.lean" until Ctx','borrow "E3/LoomE3/Decode.lean" until readValue\n\n'+p+'borrow "E3/LoomE3/Decode.lean" from read until build\n\n'+build+'borrow "E3/LoomE3/Decode.lean" from repeated until Ctx')
result=result.replace('borrow "E3/LoomE3/Decode.lean" from Ctx.resolve until expr','borrow "E3/LoomE3/Decode.lean" from Ctx.resolve until rootGrounds\n\n'+root+reserved+'borrow "E3/LoomE3/Decode.lean" from tag until expr')
result=result.replace('borrow "E3/LoomE3/Decode.lean" from pattern until catalogue',pattern+'\nborrow "E3/LoomE3/Decode.lean" from rule until closure\n\n'+cl)
assert 'partial def' not in result
(src/'E4/LoomE4/Decode.lean').write_text(result)
