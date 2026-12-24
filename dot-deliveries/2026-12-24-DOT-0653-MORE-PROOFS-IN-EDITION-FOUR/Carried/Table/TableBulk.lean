import Carried.Table.TablePrice
namespace LoomE4.TableShelf
open LoomE4 Table14
set_option maxRecDepth 10000
set_option maxHeartbeats 10000000

def encPlaces : List Table14.Key → Value
  | [] => .case ⟨"list",2⟩ 0 (.tuple [])
  | k::ks => .case ⟨"list",2⟩ 1 (.tuple [encWay k,encPlaces ks])

def readsPrice (f:Table14.Key→Nat) : List Table14.Key → Nat → Pair
  | [],_=>⟨1,0⟩
  | k::ks,acc=>⟨15,0⟩+(readPrice k)+(addQuote acc (f k)).price+readsPrice f ks (acc+f k)

theorem invoke_reads {env:List Value} {es:List Expr} {args:List Value} {p q:Pair} {v:Value} {s:Site}
    (ha:Obtains program env es args p) (h:RuleBody body_reads args v q) :
    Computes program env (.call s 3 es) v (p+callQuote.price+q) := by
  obtain ⟨bs,e,hm,hc⟩:=h
  exact computes_call_ruled ha (d:=def_reads) rfl rfl hm hc

theorem reads_rule (t:Table14.Tree Value) (ks:List Table14.Key) (acc:Nat)
    (f:Table14.Key→Nat) (hf:∀ k∈ks,Table14.read t k=some (.nat (f k))) :
    RuleBody body_reads [encTree t,encPlaces ks,.nat acc] (.nat (acc+(ks.map f).sum)) (readsPrice f ks acc) := by
  induction ks generalizing acc with
  | nil=>
    simp only [encPlaces,List.map_nil,List.sum_nil,Nat.add_zero,readsPrice]
    exact ⟨[encTree t,.nat acc],_,rfl,computes_loc rfl⟩
  | cons k ks ih=>
    have hr:=read_rule t k (.nat (f k)) (hf k (by simp))
    have hs:=ih (acc+f k) (fun j hm=>hf j (List.mem_cons_of_mem _ hm))
    simp only [encPlaces,List.map_cons,List.sum_cons,←Nat.add_assoc]
    refine ⟨[encTree t,.tuple [encWay k,encPlaces ks],.nat acc],_,rfl,?_⟩
    apply Computes.cast (invoke_reads (obtains_cons (computes_loc (i:=0) rfl)
      (obtains_two (get_field (n:=1) (i:=1) rfl rfl)
        (computes_add (computes_loc (i:=2) rfl)
          (invoke_read (obtains_two (computes_loc (i:=0) rfl) (get_field (n:=1) (i:=0) rfl rfl)) hr)))) hs)
    rw [readsPrice]
    apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,callQuote,show bits 0=1 by decide,show bits 1=1 by decide] <;> omega

def grow : Nat → Table14.Tree Value → Table14.Tree Value
  | 0,t=>t
  | n+1,t=>grow n (.fork t t t t)
def zerosPrice : Nat → Pair
  | 0 => ⟨3,0⟩+(compareQuote 0 0).price
  | n+1 => ⟨18,5⟩+(compareQuote (n+1) 0).price+(subQuote (n+1) 1).price+zerosPrice n

theorem invoke_zeros {env:List Value} {es:List Expr} {args:List Value} {p q:Pair} {v:Value} {s:Site}
    (ha:Obtains program env es args p) (h:Computes program args body_zeros v q) :
    Computes program env (.call s 1 es) v (p+callQuote.price+q) :=
  computes_call ha (d:=def_zeros) rfl rfl h

theorem zeros_body (d:Nat) (t:Table14.Tree Value) :
    Computes program [.nat d,encTree t] body_zeros (encTree (grow d t)) (zerosPrice d) := by
  induction d generalizing t with
  | zero=>
    rw [body_zeros,grow,zerosPrice]
    apply Computes.cast (computes_caseOf (computes_compare (computes_loc (i:=0) rfl) computes_lit) rfl (computes_loc (i:=2) rfl))
    apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote] <;> omega
  | succ d ih=>
    rw [body_zeros,grow,zerosPrice]
    have h:=ih (.fork t t t t)
    have hs:(d+1)-1=d:=by omega
    have hsub:=computes_sub (P:=program) (env:=[.nat (d+1),encTree t]) (s:=⟨"zeros","fewer"⟩)
      (computes_loc (s:=⟨"zeros","levels2"⟩) (i:=0) rfl)
      (computes_lit (s:=⟨"zeros","by_one"⟩) (v:=.nat 1))
    rw [hs] at hsub
    have ht:=computes_tup (P:=program) (env:=[.nat (d+1),encTree t]) (s:=⟨"zeros","fork"⟩)
      (obtains_cons (computes_loc (s:=⟨"zeros","tree0"⟩) (i:=1) rfl)
        (obtains_cons (computes_loc (s:=⟨"zeros","tree1"⟩) (i:=1) rfl)
          (obtains_two (computes_loc (s:=⟨"zeros","tree2"⟩) (i:=1) rfl) (computes_loc (s:=⟨"zeros","tree3"⟩) (i:=1) rfl))))
    have hcall:=invoke_zeros (s:=⟨"zeros","again"⟩) (obtains_two hsub ht) h
    apply Computes.cast (computes_caseOf (computes_compare (computes_loc (i:=0) rfl) computes_lit) (by simp [orderOf,analyse,order,findArm]) hcall)
    apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote,callQuote,tupleQuote,encTree_h] <;> omega

theorem grow_fork (d:Nat) (t:Table14.Tree Value) : grow d (.fork t t t t)=.fork (grow d t) (grow d t) (grow d t) (grow d t) := by
  induction d generalizing t with
  | zero=>rfl
  | succ d ih=>simp only [grow];exact ih (.fork t t t t)

theorem grow_leaf (d:Nat) (v:Value) : grow d (.leaf v)=Table14.zeros d v := by
  induction d with
  | zero=>rfl
  | succ d ih=>rw [grow,grow_fork,ih,Table14.zeros]

end LoomE4.TableShelf
