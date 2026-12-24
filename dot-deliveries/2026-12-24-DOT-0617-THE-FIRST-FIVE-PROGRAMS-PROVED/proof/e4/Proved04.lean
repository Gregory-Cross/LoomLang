import Program04
namespace LoomE4.First04
def sumFields : List Value → Value
 | [] => .nat 0
 | v::vs => (primEvent .add v (sumFields vs)).2
def answer : Value → Value
 | .tuple vs => sumFields vs
 | _ => .none
def testPrice (x:Value) (i:Nat) : Pair :=
 localQuote.price+(localQuote.price+(lengthEvent x).1.price)+(primEvent .compare (.nat i) (lengthEvent x).2).1.price
def suffixPrice (vs:List Value) : Nat → List Value → Pair
 | i, [] => testPrice (.tuple vs) i + literalQuote.price
 | i, v::rest => testPrice (.tuple vs) i +
   ((localQuote.price+localQuote.price+(getEvent (.tuple vs) (.nat i)).1.price)+
    (localQuote.price+(localQuote.price+literalQuote.price+(addQuote i 1).price)+⟨0,0⟩+callQuote.price+suffixPrice vs (i+1) rest)+
    (primEvent .add v (sumFields rest)).1.price)
def walkPrice (x:Value) : Pair := match x with
 | .tuple vs => suffixPrice vs 0 vs
 | _ => testPrice x 0
def price (x:Value) : Pair := entryQuote.price+(localQuote.price+literalQuote.price+⟨0,0⟩+callQuote.price+walkPrice x)
theorem walk_compute (vs pre rest:List Value) (h:vs=pre++rest) :
 Computes program [.tuple vs,.nat pre.length] body_walk (sumFields rest) (suffixPrice vs pre.length rest) := by
 induction rest generalizing pre with
 | nil =>
   have he:pre.length=vs.length:=by simp [h]
   apply computes_caseOf (computes_prim (computes_loc rfl) (computes_len (computes_loc rfl))) _ (computes_lit (env:=[.empty,.tuple vs,.nat pre.length]) (s:=⟨"walk","done"⟩) (v:=.nat 0))
   simp [primEvent,orderOf,order,analyse,findArm,he,lengthEvent]
 | cons v rest ih =>
   have hl:pre.length<vs.length:=by simp [h]
   have hg:vs[pre.length]?=some v:=by simp [h]
   have hn:vs=(pre++[v])++rest:=by rw [h];simp
   have ht:=ih (pre++[v]) hn
   simp only [List.length_append,List.length_singleton] at ht
   have hc : Computes program [.tuple vs,.nat pre.length] (.get ⟨"walk","field"⟩ (.loc ⟨"walk","t2"⟩ 0) (.loc ⟨"walk","i2"⟩ 1)) v (localQuote.price+localQuote.price+(getEvent (.tuple vs) (.nat pre.length)).1.price) := by
     simpa [getEvent,hg] using (computes_get_inside (P:=program) (env:=[.tuple vs,.nat pre.length]) (s:=⟨"walk","field"⟩) (e:=.loc ⟨"walk","t2"⟩ 0) (i:=.loc ⟨"walk","i2"⟩ 1) (computes_loc rfl) (computes_loc rfl) hg)
   have hi : Computes program [.tuple vs,.nat pre.length] (.prim ⟨"walk","inc"⟩ .add (.loc ⟨"walk","i3"⟩ 1) (.lit ⟨"walk","one"⟩ (.nat 1))) (.nat (pre.length+1)) (localQuote.price+literalQuote.price+(addQuote pre.length 1).price) :=
     computes_prim (computes_loc (show ([.tuple vs,.nat pre.length] : List Value)[1]? = some (.nat pre.length) from rfl)) computes_lit
   apply computes_caseOf (computes_prim (computes_loc rfl) (computes_len (computes_loc rfl))) _ (computes_prim (s:=⟨"walk","step"⟩) hc (computes_call (s:=⟨"walk","tail"⟩) (P:=program) (d:=def_walk) (f:=1) (obtains_cons (computes_loc (s:=⟨"walk","t3"⟩) (i:=0) rfl) (obtains_cons hi obtains_nil)) rfl rfl ht))
   simp [primEvent,orderOf,order,analyse,findArm,hl,lengthEvent]
theorem whole (x:Value):Returns program x (answer x) (price x) := by
 apply program_returns_whole rfl rfl (computes_call (obtains_cons (computes_loc rfl) (obtains_cons computes_lit obtains_nil)) rfl rfl _)
 cases x with
 | tuple vs => exact walk_compute vs [] vs rfl
 | nat n => exact computes_caseOf_outside (computes_prim (computes_loc rfl) (computes_len (computes_loc rfl))) rfl
 | case c j v => exact computes_caseOf_outside (computes_prim (computes_loc rfl) (computes_len (computes_loc rfl))) rfl
theorem answer_value (x:Value):program.value 0 [x]=some (answer x) := by
 obtain ⟨o,hr,_,hp,_⟩:=whole x (price x)
 exact value_of_run hr (hp (by exact ⟨Nat.le_refl _,Nat.le_refl _⟩)).1
theorem answer_run {σ x k o v}(h:Runs program σ x k o)(hr:o.result=.returned v):v=answer x :=
 Option.some.inj ((value_of_run h hr).symm.trans (answer_value x))
theorem natural_sum (ns:List Nat):sumFields (ns.map Value.nat)=.nat ns.sum := by
 induction ns with
 | nil=>rfl
 | cons n ns ih=>simp [sumFields,ih,primEvent]
theorem field_kinds (vs:List Value): (∃ n,sumFields vs=.nat n) ↔ ∃ ns:List Nat,vs=ns.map Value.nat := by
 induction vs with
 | nil=>exact ⟨fun _=>⟨[],rfl⟩,fun _=>⟨0,rfl⟩⟩
 | cons v vs ih=>
   constructor
   · rintro ⟨n,hn⟩
     cases v with
     | nat m=>
       cases he:sumFields vs with
       | nat t=>
         obtain ⟨ns,hs⟩:=ih.mp ⟨t,he⟩
         exact ⟨m::ns,by simp [hs]⟩
       | tuple ts=>simp [sumFields,he,primEvent,Value.none] at hn
       | case c j p=>simp [sumFields,he,primEvent,Value.none] at hn
     | tuple ts=>simp [sumFields,primEvent,Value.none] at hn
     | case c j p=>simp [sumFields,primEvent,Value.none] at hn
   · rintro ⟨ns,hs⟩
     exact ⟨ns.sum,by rw [hs,natural_sum]⟩
theorem nonnatural_none (vs:List Value) (h:¬∃ ns:List Nat,vs=ns.map Value.nat):sumFields vs=.none := by
 cases vs with
 | nil=>exact False.elim (h ⟨[],rfl⟩)
 | cons v vs=>
   have hn:¬∃ n,sumFields (v::vs)=.nat n:=fun hn=>h ((field_kinds _).1 hn)
   cases v <;> cases he:sumFields vs <;> simp [sumFields,he,primEvent] at hn ⊢
#print axioms answer_value
#print axioms answer_run
#print axioms natural_sum
#print axioms field_kinds
#print axioms nonnatural_none
#print axioms walk_compute
#print axioms whole
end LoomE4.First04
