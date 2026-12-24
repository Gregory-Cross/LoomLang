import Endpoint650
namespace LoomE3.Walk650
open Common646 Common650 ShortestShelf
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false

def NegFlag (v:Value):Prop:=v=no ∨ v=.none ∨ v=yes
theorem endFlag {w n a b v}(h:WalkOut n a b w):NegFlag (endTestValue w v):=by
 rcases h with h|⟨c,x,y,hc,hx,hy,h⟩
 · subst w;exact Or.inr (Or.inl rfl)
 · subst w
   by_cases he:c=v <;> simp [NegFlag,endTestValue,flag,yes,no,he]
theorem boolFlag (b:Bool):NegFlag (flag b):=by cases b <;> simp [NegFlag,flag,yes,no]
theorem neg_loc {env:List Value}{s:Site}{i:Nat}{v:Value}(h:env[i]?=some v):
 BExpr program env (.loc s i) v U:=⟨_,computes_loc h,leR _⟩
theorem neg_lit {env:List Value}{s:Site}{v:Value}:BExpr program env (.lit s v) v U:=
 ⟨_,computes_lit,leR _⟩
theorem negGetConst {env:List Value}{s l r:Site}{vs:List Value}{j i B:Nat}{v:Value}
 (h:env[j]?=some (.tuple vs))(hv:vs[i]?=some v)(hi:bits i≤B):
 BExpr program env (.get s (.loc l j) (.lit r (.nat i))) v (U+U+J B):=by
 have hq:=get_inside_bound hi
 have hq':(getEvent (.tuple vs) (.nat i)).1.price≤J B:=by simpa [getEvent,hv] using hq
 have hh:=BExpr.get (s:=s) (neg_loc (s:=l) h) (neg_lit (s:=r) (v:=.nat i)) hq'
 simpa [getEvent,hv] using hh
theorem negLet {env:List Value}{site:Site}{e f:Expr}{w:Value}{p q:Pair}
 (h:BExpr program env e w p)(k:∃ v,BExpr program (w::env) f v q):
 ∃ v,BExpr program env (.letIn site e f) v (p+q):=by
 obtain ⟨v,hv⟩:=k
 exact ⟨v,BExpr.letIn h hv⟩
theorem negGuard {env:List Value}{site noSite:Site}{e f:Expr}{w:Value}{p q:Pair}
 (h:BExpr program env e w p)(hw:NegFlag w)
 (k:w=yes→∃ v,BExpr program (.empty::env) f v q):
 ∃ v,BExpr program env (.caseOf site e truth [(0,.lit noSite no),(1,f)] none) v (p+U+q):=by
 rcases hw with he|he|he
 · subst w
   have h':BExpr program env (.caseOf site e truth [(0,.lit noSite no),(1,f)] none) no (p+U):=
      BExpr.caseOf h rfl (neg_lit (s:=noSite) (v:=no) (env:=.empty::env))
   exact ⟨no,h'.weaken (by simp [Pair.le_def])⟩
 · subst w
   exact ⟨.none,(BExpr.outside h (by rfl)).weaken (by simp [Pair.le_def,U] <;> omega)⟩
 · subst w
   obtain ⟨v,hv⟩:=k rfl
   have h':BExpr program env (.caseOf site e truth [(0,.lit noSite no),(1,f)] none) v (p+q):=BExpr.caseOf h rfl hv
   exact ⟨v,h'.weaken (by simp [Pair.le_def,U] <;> omega)⟩

def negWalkSubExpr (p:Nat→Site)(g m c n v idx:Nat):Expr:=
 .call (p 0) 1 [.loc (p 1) g,.loc (p 2) m,.get (p 3) (.loc (p 4) c) (.lit (p 5) (.nat idx)),
 .prim (p 6) .sub (.loc (p 7) n) (.lit (p 8) (.nat 1)),.loc (p 9) v]
def negWalkPlainExpr (p:Nat→Site)(g m c n v idx:Nat):Expr:=
 .call (p 0) 1 [.loc (p 1) g,.loc (p 2) m,.get (p 3) (.loc (p 4) c) (.lit (p 5) (.nat idx)),
 .loc (p 6) n,.loc (p 7) v]
def walkSubLocal (B:Nat):Pair:=bill B 10 0 0 1 1 0 0 0
def walkPlainLocal (B:Nat):Pair:=bill B 8 0 0 0 1 0 0 0

theorem negWalkSub_bound (B n M start:Nat)(G:List Edges.Edge)(ids:List Nat)(out:Value)
 (env:List Value)(p:Nat→Site)(g m c ni v idx:Nat)(cert:List Value)
 (hg:env[g]?=some (gv G))(hm:env[m]?=some (.nat G.length))(hc:env[c]?=some (.tuple cert))
 (hn:env[ni]?=some (.nat n))(hv:env[v]?=some (.nat start))(hidx:cert[idx]?=some (nv ids))
 (hni:bits n≤B)(hbi:bits idx≤B)(h1:1≤B)
 (hcall:BCall program 1 [gv G,.nat G.length,nv ids,.nat (n-1),.nat start] out (boundedBill B ids.length)):
 BExpr program env (negWalkSubExpr p g m c ni v idx) out (walkSubLocal B+boundedBill B ids.length):=by
 have hget:=negGetConst (s:=p 3) (l:=p 4) (r:=p 5) hc hidx hbi
 have hsub:BExpr program env (.prim (p 6) .sub (.loc (p 7) ni) (.lit (p 8) (.nat 1))) (.nat (n-1)) (U+U+S B):=
   BExpr.prim (s:=p 6) (op:=.sub) (neg_loc hn) (neg_lit) (sub_bound hni h1)
 unfold negWalkSubExpr
 refine BExpr.weaken (BExpr.call (s:=p 0) (BArgs.cons (neg_loc hg) (BArgs.cons (neg_loc hm) (BArgs.cons hget (BArgs.cons hsub (BArgs.cons (neg_loc hv) (BArgs.nil _ _)))))) (leR _) hcall) ?_
 simp [walkSubLocal,bill,U,Q,A,S,J,L,T3,F,scale,Pair.le_def,callQuote,Quote.price,Quote.known];omega

theorem negWalkPlain_bound (B n M start:Nat)(G:List Edges.Edge)(ids:List Nat)(out:Value)
 (env:List Value)(p:Nat→Site)(g m c ni v idx:Nat)(cert:List Value)
 (hg:env[g]?=some (gv G))(hm:env[m]?=some (.nat G.length))(hc:env[c]?=some (.tuple cert))
 (hn:env[ni]?=some (.nat n))(hv:env[v]?=some (.nat start))(hidx:cert[idx]?=some (nv ids))
 (hbi:bits idx≤B)
 (hcall:BCall program 1 [gv G,.nat G.length,nv ids,.nat n,.nat start] out (boundedBill B ids.length)):
 BExpr program env (negWalkPlainExpr p g m c ni v idx) out (walkPlainLocal B+boundedBill B ids.length):=by
 have hget:=negGetConst (s:=p 3) (l:=p 4) (r:=p 5) hc hidx hbi
 unfold negWalkPlainExpr
 refine BExpr.weaken (BExpr.call (s:=p 0) (BArgs.cons (neg_loc hg) (BArgs.cons (neg_loc hm) (BArgs.cons hget (BArgs.cons (neg_loc hn) (BArgs.cons (neg_loc hv) (BArgs.nil _ _)))))) (leR _) hcall) ?_
 simp [walkPlainLocal,bill,U,Q,A,S,J,L,T3,F,scale,Pair.le_def,callQuote,Quote.price,Quote.known];omega
#print axioms negWalkSub_bound
#print axioms negWalkPlain_bound
#print axioms negGuard
end LoomE3.Walk650
