import Carried.Table.Copy
namespace LoomE4.TableShelf
open LoomE4 Table14
set_option maxRecDepth 10000
set_option maxHeartbeats 10000000
set_option linter.unusedSimpArgs false

def readPrice (k:Table14.Key) : Pair :=
  ⟨1+6*k.length+(k.map fun i=>bits i.val).sum,0⟩
def changePrice (k:Table14.Key) (v:Value) : Pair := ⟨34*k.length+v.h+3,5*k.length+2⟩
theorem encTree_h (t:Table14.Tree Value) : (encTree t).h=1 := by cases t <;> rfl

/-- The rules rs, called with args, compute v at the price p. The call itself and its arguments are not in p. -/
def Ruled (P:Program) (rs:List Rule) (args:List Value) (v:Value) (p:Pair) : Prop :=
  ∃ bs e, firstMatch rs args=some (bs,e) ∧ Computes P bs e v p
theorem invoke_read_any {P : Program} {n : String} {f : Nat} (hP : P.defs[f]? = some (readDef n f)) {env:List Value} {es:List Expr} {args:List Value} {p q:Pair} {v:Value} {s:Site}
    (ha:Obtains P env es args p) (h:Ruled P (readBody n f) args v q) :
    Computes P env (.call s f es) v (p+callQuote.price+q) := by
  obtain ⟨bs,e,hm,hc⟩:=h
  exact computes_call_ruled ha (d:=readDef n f) hP rfl hm hc
theorem invoke_change_any {P : Program} {m : String} {g : Nat} (hP : P.defs[g]? = some (changeDef m g)) {env:List Value} {es:List Expr} {args:List Value} {p q:Pair} {v:Value} {s:Site}
    (ha:Obtains P env es args p) (h:Ruled P (changeBody m g) args v q) :
    Computes P env (.call s g es) v (p+callQuote.price+q) := by
  obtain ⟨bs,e,hm,hc⟩:=h
  exact computes_call_ruled ha (d:=changeDef m g) hP rfl hm hc

theorem get_child {P:Program} {env:List Value} {s s' s'':Site} {a b c e:Table14.Tree Value}
    {i j:Nat} {v:Value}
    (henv:env[j]?=some (.tuple [encTree a,encTree b,encTree c,encTree e]))
    (hi:[encTree a,encTree b,encTree c,encTree e][i]?=some v) :
    Computes P env (.get s (.loc s' j) (.lit s'' (.nat i))) v ⟨4+bits i,0⟩ :=
  (computes_get_inside (computes_loc henv) computes_lit hi).cast (by apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote] <;> omega)

theorem read_rule_any {P : Program} {n : String} {f : Nat} (hP : P.defs[f]? = some (readDef n f)) (t:Table14.Tree Value) (k:Table14.Key) (v:Value)
    (hr:Table14.read t k=some v) :
    Ruled P (readBody n f) [encTree t,encWay k] v (readPrice k) := by
  induction k generalizing t with
  | nil=>
    cases t with
    | leaf x=>
      rw [Table14.read] at hr;cases hr
      refine ⟨[v],_,rfl,?_⟩
      exact computes_loc rfl
    | fork a b c e=>simp [Table14.read] at hr
  | cons i is ih=>
    cases t with
    | leaf x=>simp [Table14.read] at hr
    | fork a b c e=>
      rw [Table14.read] at hr
      rcases Table14.digits i with rfl|rfl|rfl|rfl
      · have h:=ih a (by simpa [Table14.select] using hr)
        refine ⟨[encTree (.fork a b c e),encWay is],_,rfl,?_⟩
        apply Computes.cast (invoke_read_any hP (obtains_two (get_child (i:=0) (j:=0) rfl rfl) (computes_loc (i:=1) rfl)) h)
        apply Pair.ext' <;> simp [readPrice,Pair.add_W,Pair.add_C,Quote.price,Quote.known,callQuote,localQuote,Fin.val_zero,Fin.val_one,show (2:Fin 4).val=2 by decide,show (3:Fin 4).val=3 by decide] <;> omega
      · have h:=ih b (by simpa [Table14.select] using hr)
        refine ⟨[encTree (.fork a b c e),encWay is],_,rfl,?_⟩
        apply Computes.cast (invoke_read_any hP (obtains_two (get_child (i:=1) (j:=0) rfl rfl) (computes_loc (i:=1) rfl)) h)
        apply Pair.ext' <;> simp [readPrice,Pair.add_W,Pair.add_C,Quote.price,Quote.known,callQuote,localQuote,Fin.val_zero,Fin.val_one,show (2:Fin 4).val=2 by decide,show (3:Fin 4).val=3 by decide] <;> omega
      · have h:=ih c (by simpa [Table14.select] using hr)
        refine ⟨[encTree (.fork a b c e),encWay is],_,rfl,?_⟩
        apply Computes.cast (invoke_read_any hP (obtains_two (get_child (i:=2) (j:=0) rfl rfl) (computes_loc (i:=1) rfl)) h)
        apply Pair.ext' <;> simp [readPrice,Pair.add_W,Pair.add_C,Quote.price,Quote.known,callQuote,localQuote,Fin.val_zero,Fin.val_one,show (2:Fin 4).val=2 by decide,show (3:Fin 4).val=3 by decide] <;> omega
      · have h:=ih e (by simpa [Table14.select] using hr)
        refine ⟨[encTree (.fork a b c e),encWay is],_,rfl,?_⟩
        apply Computes.cast (invoke_read_any hP (obtains_two (get_child (i:=3) (j:=0) rfl rfl) (computes_loc (i:=1) rfl)) h)
        apply Pair.ext' <;> simp [readPrice,Pair.add_W,Pair.add_C,Quote.price,Quote.known,callQuote,localQuote,Fin.val_zero,Fin.val_one,show (2:Fin 4).val=2 by decide,show (3:Fin 4).val=3 by decide] <;> omega
theorem change_rule_any {P : Program} {m : String} {g : Nat} (hP : P.defs[g]? = some (changeDef m g)) (t:Table14.Tree Value) (k:Table14.Key) (v:Value) (u:Table14.Tree Value)
    (hr:Table14.change t k v=some u) :
    Ruled P (changeBody m g) [encTree t,encWay k,v] (encTree u) (changePrice k v) := by
  induction k generalizing t u with
  | nil=>
    cases t with
    | leaf x=>
      rw [Table14.change] at hr;cases hr
      refine ⟨[x,v],_,rfl,?_⟩
      apply Computes.cast (computes_cas (computes_loc (i:=1) rfl))
      apply Pair.ext' <;> simp [changePrice,Pair.add_W,Pair.add_C,Quote.price,Quote.known,caseQuote,localQuote] <;> omega
    | fork a b c e=>simp [Table14.change] at hr
  | cons i is ih=>
    cases t with
    | leaf x=>simp [Table14.change] at hr
    | fork a b c e=>
      rw [Table14.change] at hr
      cases hchild:Table14.change (Table14.select i a b c e) is v with
      | none=>simp [hchild] at hr
      | some w=>
        simp only [hchild,Option.map_some,Option.some.injEq] at hr
        subst u
        rcases Table14.digits i with rfl|rfl|rfl|rfl
        · have h:=ih a w (by simpa [Table14.select] using hchild)
          refine ⟨[encTree (.fork a b c e),encWay is,v],_,rfl,?_⟩
          simp only [Table14.replace,show (0:Fin 4)=(0:Fin 4) by rfl,ite_true,show (1:Fin 4)≠0 by decide,show (2:Fin 4)≠0 by decide,show (2:Fin 4)≠1 by decide,show (3:Fin 4)≠0 by decide,show (3:Fin 4)≠1 by decide,show (3:Fin 4)≠2 by decide,ite_false,encTree]
          apply Computes.cast (computes_tup (obtains_cons (invoke_change_any hP (obtains_cons (get_child (i:=0) (j:=0) rfl rfl) (obtains_two (computes_loc (i:=1) rfl) (computes_loc (i:=2) rfl))) h) (obtains_cons (get_child (i:=1) (j:=0) rfl rfl) (obtains_two (get_child (i:=2) (j:=0) rfl rfl) (get_child (i:=3) (j:=0) rfl rfl)))))
          apply Pair.ext' <;> simp [changePrice,Pair.add_W,Pair.add_C,Quote.price,Quote.known,callQuote,localQuote,tupleQuote,encTree_h,show bits 0=1 by decide,show bits 1=1 by decide,show bits 2=2 by decide,show bits 3=2 by decide] <;> omega
        · have h:=ih b w (by simpa [Table14.select] using hchild)
          refine ⟨[encTree (.fork a b c e),encWay is,v],_,rfl,?_⟩
          simp only [Table14.replace,show (1:Fin 4)=(1:Fin 4) by rfl,ite_true,show (1:Fin 4)≠0 by decide,show (2:Fin 4)≠0 by decide,show (2:Fin 4)≠1 by decide,show (3:Fin 4)≠0 by decide,show (3:Fin 4)≠1 by decide,show (3:Fin 4)≠2 by decide,ite_false,encTree]
          apply Computes.cast (computes_tup (obtains_cons (get_child (i:=0) (j:=0) rfl rfl) (obtains_cons (invoke_change_any hP (obtains_cons (get_child (i:=1) (j:=0) rfl rfl) (obtains_two (computes_loc (i:=1) rfl) (computes_loc (i:=2) rfl))) h) (obtains_two (get_child (i:=2) (j:=0) rfl rfl) (get_child (i:=3) (j:=0) rfl rfl)))))
          apply Pair.ext' <;> simp [changePrice,Pair.add_W,Pair.add_C,Quote.price,Quote.known,callQuote,localQuote,tupleQuote,encTree_h,show bits 0=1 by decide,show bits 1=1 by decide,show bits 2=2 by decide,show bits 3=2 by decide] <;> omega
        · have h:=ih c w (by simpa [Table14.select] using hchild)
          refine ⟨[encTree (.fork a b c e),encWay is,v],_,rfl,?_⟩
          simp only [Table14.replace,show (2:Fin 4)=(2:Fin 4) by rfl,ite_true,show (1:Fin 4)≠0 by decide,show (2:Fin 4)≠0 by decide,show (2:Fin 4)≠1 by decide,show (3:Fin 4)≠0 by decide,show (3:Fin 4)≠1 by decide,show (3:Fin 4)≠2 by decide,ite_false,encTree]
          apply Computes.cast (computes_tup (obtains_cons (get_child (i:=0) (j:=0) rfl rfl) (obtains_cons (get_child (i:=1) (j:=0) rfl rfl) (obtains_two (invoke_change_any hP (obtains_cons (get_child (i:=2) (j:=0) rfl rfl) (obtains_two (computes_loc (i:=1) rfl) (computes_loc (i:=2) rfl))) h) (get_child (i:=3) (j:=0) rfl rfl)))))
          apply Pair.ext' <;> simp [changePrice,Pair.add_W,Pair.add_C,Quote.price,Quote.known,callQuote,localQuote,tupleQuote,encTree_h,show bits 0=1 by decide,show bits 1=1 by decide,show bits 2=2 by decide,show bits 3=2 by decide] <;> omega
        · have h:=ih e w (by simpa [Table14.select] using hchild)
          refine ⟨[encTree (.fork a b c e),encWay is,v],_,rfl,?_⟩
          simp only [Table14.replace,show (3:Fin 4)=(3:Fin 4) by rfl,ite_true,show (1:Fin 4)≠0 by decide,show (2:Fin 4)≠0 by decide,show (2:Fin 4)≠1 by decide,show (3:Fin 4)≠0 by decide,show (3:Fin 4)≠1 by decide,show (3:Fin 4)≠2 by decide,ite_false,encTree]
          apply Computes.cast (computes_tup (obtains_cons (get_child (i:=0) (j:=0) rfl rfl) (obtains_cons (get_child (i:=1) (j:=0) rfl rfl) (obtains_two (get_child (i:=2) (j:=0) rfl rfl) (invoke_change_any hP (obtains_cons (get_child (i:=3) (j:=0) rfl rfl) (obtains_two (computes_loc (i:=1) rfl) (computes_loc (i:=2) rfl))) h)))))
          apply Pair.ext' <;> simp [changePrice,Pair.add_W,Pair.add_C,Quote.price,Quote.known,callQuote,localQuote,tupleQuote,encTree_h,show bits 0=1 by decide,show bits 1=1 by decide,show bits 2=2 by decide,show bits 3=2 by decide] <;> omega
end LoomE4.TableShelf
