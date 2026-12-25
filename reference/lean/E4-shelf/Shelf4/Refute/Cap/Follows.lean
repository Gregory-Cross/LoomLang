import Shelf4.Refute.Cap.Rows
namespace LoomE4.RefuteCap
set_option linter.unusedVariables false
open ExactBody Caps Refute
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
def fEnv (T:List (List Nat))(k:Nat)(c:Value)(j:Nat)(p q:Value):List Value:=
 [tableV T,.nat k,c,.nat j,p,q]
def missingPrice (j k:Nat):Pair:=⟨4,0⟩+pickPrice j+⟨bits k+2,0⟩
def latePrice (j i k:Nat):Pair:=⟨5,0⟩+pickPrice j+(compareQuote i k).price
def diffMask (a p:Nat):Nat:=a^^^(a&&&p)
def pNext (D E p:Nat):Nat:=if D=0 then p|||E else p
def qNext (D _E q:Nat):Nat:=if D=0 then q else q|||D
def single (D:Nat):Prop:=D&&&(D-1)=0
instance (D:Nat):Decidable (single D):=inferInstanceAs (Decidable (D&&&(D-1)=0))
def fResult (D E:Nat)(v:Value):Value:=
 if D=0 then if E=0 then yesV else if single E then v else noV
 else if E=0 then if single D then v else noV else noV
def fPrefix (j i k a b p q:Nat):Pair:=
 pickPrice j+(compareQuote i k).price+pickPrice i+pickPrice 0+pickPrice 1+
 (andQuote a p).price+(xorQuote a (a&&&p)).price+
 (andQuote b q).price+(xorQuote b (b&&&q)).price+
 (compareQuote (diffMask a p) 0).price+(compareQuote (diffMask b q) 0).price
def fSinglePrice (j D mask:Nat)(r:Pair):Pair:=
 (subQuote D 1).price+(andQuote D (D-1)).price+(compareQuote (D&&&(D-1)) 0).price+
 if single D then ⟨33,0⟩+(addQuote j 1).price+(orQuote mask D).price+r else ⟨25,0⟩
def fValidPrice (j i k a b p q:Nat)(r:Pair):Pair:=
 let D:=diffMask a p;let E:=diffMask b q
 fPrefix j i k a b p q+
 if D=0 then if E=0 then ⟨21,0⟩ else fSinglePrice j E p r
 else if E=0 then fSinglePrice j D q r else ⟨21,0⟩

theorem follows_missing (T:List (List Nat))(k j:Nat)(c:List Nat)(p q:Value)(h:c[j]?=none):
 Call program 1 (fEnv T k (rowV c) j p q) Value.none (missingPrice j k):=by
 have hg:=row_get_miss c j h
 refine Or.inl ⟨def_follows,body_follows,rfl,rfl,eval_sound noCalls_ok _ 140 _ _ _ ?_⟩
 simp [eval,args,body_follows,fEnv,hg,primEvent,analyse,option,order,Value.none,missingPrice,pickPrice,outsideQuote,wrongQuote,Value.h,Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote] <;>
  apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega
theorem follows_absent (T:List (List Nat))(k j:Nat)(p q:Value):
 Call program 1 (fEnv T k Value.none j p q) Value.none (missingPrice j k):=by
 refine Or.inl ⟨def_follows,body_follows,rfl,rfl,eval_sound noCalls_ok _ 140 _ _ _ ?_⟩
 simp [eval,args,body_follows,fEnv,absent_get,getEvent,primEvent,analyse,option,order,Value.none,missingPrice,pickPrice,wrongPickQuote,wrongQuote,Value.h,Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote] <;>
  apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega
theorem follows_late (T:List (List Nat))(k j i:Nat)(c:List Nat)(p q:Value)(h:c[j]?=some i)(hi:k≤i):
 Call program 1 (fEnv T k (rowV c) j p q) noV (latePrice j i k):=by
 have hg:=row_get_hit c j i h
 refine Or.inl ⟨def_follows,body_follows,rfl,rfl,eval_sound noCalls_ok _ 140 _ _ _ ?_⟩
 have hni:¬i<k:=by omega
 by_cases he:i=k
 · simp [eval,args,body_follows,fEnv,hg,primEvent,analyse,findArm,orderOf,order,option,hni,he,noV,latePrice,pickPrice,pickQuote,Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote] <;> apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega
 · simp [eval,args,body_follows,fEnv,hg,primEvent,analyse,findArm,orderOf,order,option,hni,he,noV,latePrice,pickPrice,pickQuote,Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote] <;> apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega
theorem follows_valid (T:List (List Nat))(k j i a b p q:Nat)(c t:List Nat)(v:Value)(r:Pair)
 (hi:i<k)(hc:c[j]?=some i)(ht:T[i]?=some (a::b::t))
 (hr:Call program 1 (fEnv T k (rowV c) (j+1) (.nat (pNext (diffMask a p) (diffMask b q) p)) (.nat (qNext (diffMask a p) (diffMask b q) q))) v r):
 Call program 1 (fEnv T k (rowV c) j (.nat p) (.nat q)) (fResult (diffMask a p) (diffMask b q) v) (fValidPrice j i k a b p q r):=by
 let o:=extendO NoCalls 1 (fEnv T k (rowV c) (j+1) (.nat (pNext (diffMask a p) (diffMask b q) p)) (.nat (qNext (diffMask a p) (diffMask b q) q))) v r
 have ho:=extendO_ok noCalls_ok hr
 have h1:=row_get_hit c j i hc
 have h2:=table_get_hit T i (a::b::t) ht
 have h3:=row_get_hit (a::b::t) 0 a (by rfl)
 have h4:=row_get_hit (a::b::t) 1 b (by rfl)
 refine Or.inl ⟨def_follows,body_follows,rfl,rfl,eval_sound ho _ 140 _ _ _ ?_⟩
 by_cases hd:a^^^(a&&&p)=0
 · by_cases he:b^^^(b&&&q)=0
   · simp [eval,args,body_follows,fEnv,h1,h2,h3,h4,primEvent,analyse,findArm,orderOf,order,option,hi,diffMask,hd,he,yesV,noV,o,extendO_hit,pNext,qNext,fResult,fValidPrice,fPrefix,fSinglePrice,pickQuote,pickPrice,single,Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;> apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega
   · by_cases hs:single (b^^^(b&&&q))
     · simp [eval,args,body_follows,fEnv,h1,h2,h3,h4,primEvent,analyse,findArm,orderOf,order,option,hi,diffMask,hd,he,single] at hs
       simp [eval,args,body_follows,fEnv,h1,h2,h3,h4,primEvent,analyse,findArm,orderOf,order,option,hi,diffMask,hd,he,hs,yesV,noV,o,extendO_hit,pNext,qNext,fResult,fValidPrice,fPrefix,fSinglePrice,pickQuote,pickPrice,single,Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;> apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega
     · simp [single] at hs
       simp [eval,args,body_follows,fEnv,h1,h2,h3,h4,primEvent,analyse,findArm,orderOf,order,option,hi,diffMask,hd,he,hs,yesV,noV,o,extendO_hit,pNext,qNext,fResult,fValidPrice,fPrefix,fSinglePrice,pickQuote,pickPrice,single,Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;> apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega
 · by_cases he:b^^^(b&&&q)=0
   · by_cases hs:single (a^^^(a&&&p))
     · simp [single] at hs
       simp [eval,args,body_follows,fEnv,h1,h2,h3,h4,primEvent,analyse,findArm,orderOf,order,option,hi,diffMask,hd,he,hs,yesV,noV,o,extendO_hit,pNext,qNext,fResult,fValidPrice,fPrefix,fSinglePrice,pickQuote,pickPrice,single,Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;> apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega
     · simp [single] at hs
       simp [eval,args,body_follows,fEnv,h1,h2,h3,h4,primEvent,analyse,findArm,orderOf,order,option,hi,diffMask,hd,he,hs,yesV,noV,o,extendO_hit,pNext,qNext,fResult,fValidPrice,fPrefix,fSinglePrice,pickQuote,pickPrice,single,Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;> apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega
   · simp [eval,args,body_follows,fEnv,h1,h2,h3,h4,primEvent,analyse,findArm,orderOf,order,option,hi,diffMask,hd,he,yesV,noV,o,extendO_hit,pNext,qNext,fResult,fValidPrice,fPrefix,fSinglePrice,pickQuote,pickPrice,single,Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;> apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega
end LoomE4.RefuteCap
