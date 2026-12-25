import Mod693
import Shelf4.Meaning
namespace Cover693
open LoomE4
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

def yes : Value:=.case truth 1 .empty
def no : Value:=.case truth 0 .empty
def at_ (f s:String):Site:=⟨f,s⟩
def nat (f s:String)(n:Nat):Expr:=.lit (at_ f s) (.nat n)
def loc (f s:String)(i:Nat):Expr:=.loc (at_ f s) i
def litY (f s:String):Expr:=.lit (at_ f s) yes
def litN (f s:String):Expr:=.lit (at_ f s) no
def prim (f s:String)(op:PrimOp)(l r:Expr):Expr:=.prim (at_ f s) op l r
def call (f s:String)(i:Nat)(es:List Expr):Expr:=.call (at_ f s) i es
def get (f s:String)(t i:Expr):Expr:=.get (at_ f s) t i
def len (f s:String)(t:Expr):Expr:=.len (at_ f s) t
def rem (f s:String)(x y:Expr):Expr:=get f (s++"get") (prim f (s++"div") .divmod x y) (nat f (s++"one") 1)
def minusOne (f s:String)(x:Expr):Expr:=prim f (s++"sub") .sub x (nat f (s++"one") 1)
def gate (f s:String)(c:Choice)(j:Nat)(subject succeed fail:Expr):Expr:=
 .caseOf (at_ f s) subject c [(j,succeed)] (some fail)

def modBody : Expr:=
 let f:="modRec"
 gate f "base" order 1 (prim f "cmp" .compare (loc f "k" 1) (nat f "zero" 0))
   (rem f "end" (loc f "x0" 3) (loc f "p0" 1))
   (call f "again" 0 [loc f "p1" 0,minusOne f "dec" (loc f "k1" 1),loc f "y1" 3,
      rem f "next" (prim f "sum" .add (loc f "x1" 2) (loc f "y2" 3)) (loc f "p2" 0)])

inductive Check where
 | gt1 | ltA | ltB | stepPos | firstLt | divides | atFirst | atStep
deriving Repr

def checks : List Check:=[.gt1,.ltA,.ltB,.stepPos,.firstLt,.divides,.atFirst,.atStep]
def tagOf : Check→Nat
 | .gt1|.stepPos=>2
 | .ltA|.ltB|.firstLt=>0
 | .divides|.atFirst|.atStep=>1

def rowSubject (c:Check)(i:Nat)(s:String):Expr:=
 let f:="row"
 let cmp:=prim f (s++"cmp") .compare
 let v:=fun j k=>loc f (s++k) (i+j)
 let z:=fun n k=>nat f (s++k) n
 match c with
 | .gt1=>cmp (v 3 "p") (z 1 "one")
 | .ltA=>cmp (v 3 "p") (v 0 "a")
 | .ltB=>cmp (v 3 "p") (v 1 "b")
 | .stepPos=>cmp (v 5 "s") (z 0 "zero")
 | .firstLt=>cmp (v 4 "r") (v 5 "s")
 | .divides=>cmp (rem f (s++"r0") (v 2 "M") (v 5 "s")) (z 0 "zero")
 | .atFirst=>cmp (call f (s++"rec") 0 [v 3 "p",v 4 "r",v 0 "a",v 1 "b"]) (z 0 "zero")
 | .atStep=>cmp (call f (s++"rec") 0 [v 3 "p",v 5 "s",z 0 "zero0",z 1 "one"]) (z 0 "zero")

def rowExpr : List Check→Nat→Nat→Expr
 | [],_,n=>litY "row" ("yes"++toString n)
 | c::cs,i,n=>
   let s:="c"++toString n++"_"
   gate "row" (s++"gate") order (tagOf c) (rowSubject c i s)
     (rowExpr cs (i+1) (n+1)) (litN "row" (s++"no"))

def rowBody:=rowExpr checks 0 0

def field (f s:String)(rows k fieldIdx:Nat):Expr:=
 get f (s++"field") (get f (s++"row") (loc f (s++"rows") rows)
    (minusOne f (s++"k") (loc f (s++"index") k))) (nat f (s++"fieldIndex") fieldIdx)

def allBody : Expr:=
 let f:="all"
 gate f "base" order 1 (prim f "cmp" .compare (loc f "k" 4) (nat f "zero" 0))
   (litY f "yes")
   (gate f "test" truth 1
     (call f "rowCall" 1 [loc f "a" 0,loc f "b" 1,loc f "M" 2,field f "p" 3 4 0,field f "r" 3 4 1,field f "s" 3 4 2])
     (call f "again" 2 [loc f "a1" 1,loc f "b1" 2,loc f "M1" 3,loc f "rs" 4,minusOne f "dec" (loc f "k1" 5)])
     (litN f "no"))

def hasBody : Expr:=
 let f:="has"
 gate f "base" order 1 (prim f "cmp" .compare (loc f "k" 2) (nat f "zero" 0))
   (litN f "no")
   (gate f "test" order 1 (prim f "cmpR" .compare
       (rem f "rem" (loc f "i" 1) (field f "s" 0 2 2)) (field f "r" 0 2 1))
     (litY f "yes")
     (call f "again" 3 [loc f "rs" 0,loc f "i1" 1,minusOne f "dec" (loc f "k1" 2)]))

def coverBody : Expr:=
 let f:="cover"
 gate f "base" order 1 (prim f "cmp" .compare (loc f "k" 2) (nat f "zero" 0))
   (litY f "yes")
   (gate f "test" truth 1 (call f "hasCall" 3 [loc f "rs" 0,minusOne f "dec0" (loc f "k1" 2),loc f "L" 1])
     (call f "again" 4 [loc f "rs1" 1,loc f "L1" 2,minusOne f "dec1" (loc f "k2" 3)])
     (litN f "no"))

def inp (s:String)(i j:Nat):Expr:=get "main" (s++"get") (loc "main" (s++"input") i) (nat "main" (s++"index") j)
def mainBody : Expr:=
 gate "main" "Mpos" order 2 (prim "main" "cmpM" .compare (inp "M0" 0 2) (nat "main" "zero" 0))
   (gate "main" "all" truth 1 (call "main" "allCall" 2 [inp "a" 1 0,inp "b" 1 1,inp "M1" 1 2,inp "rows" 1 3,len "main" "len" (inp "rows2" 1 3)])
     (call "main" "coverCall" 4 [inp "rows3" 2 3,len "main" "len1" (inp "rows4" 2 3),inp "M2" 2 2])
     (litN "main" "noAll"))
   (litN "main" "noM")

def program : Program:=⟨[],[⟨"modRec",4,.plain modBody⟩,⟨"row",6,.plain rowBody⟩,⟨"all",5,.plain allBody⟩,⟨"has",3,.plain hasBody⟩,⟨"cover",3,.plain coverBody⟩,⟨"main",1,.plain mainBody⟩],5⟩
def rowV (r:CoverFib690.Row):Value:=.tuple [.nat r.p,.nat r.r,.nat r.s]
def rowsV (rs:List CoverFib690.Row):Value:=.tuple (rs.map rowV)
def input (a b M:Nat)(rs:List CoverFib690.Row):Value:=.tuple [.nat a,.nat b,.nat M,rowsV rs]
def boolV (b:Bool):Value:=if b then yes else no

theorem mod_value (p k x y:Nat):
 program.value 0 [.nat p,.nat k,.nat x,.nat y]=some (.nat (modRec p k x y)):=by
 induction k generalizing x y with
 | zero=>
   rw [value_plain (e:=modBody) rfl rfl]
   rfl
 | succ k ih=>
   rw [value_plain (e:=modBody) rfl rfl]
   have hn:k+1≠0:=by omega
   simp only [modBody,gate,prim,loc,nat,ev,evArms,evElse,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some,primEvent,orderOf,order,Nat.not_lt_zero,hn,ite_false,ite_true]
   simp only [call,ev,evs,minusOne,rem,get,prim,loc,nat,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some,primEvent,divmodOf,getEvent,Nat.add_sub_cancel,modRec]
   exact ih y ((x+y)%p)
#print axioms mod_value
end Cover693
