import Shelf4.Flow.Raw
import Shelf4.Flow.Math
namespace LoomE4.FlowShelf
open FlowGenerated Flow16
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false
def encEdge (e:Edge):Value := .tuple [.nat e.u,.nat e.v,.nat e.cap,.nat e.flow]
def encEdges (es:List Edge):Value := .tuple (es.map encEdge)
def range (n:Nat)(e:Edge):Prop := e.u<n ∧ e.v<n ∧ e.flow≤e.cap
theorem edgeV_extract {n:Nat}{a:Value}(h:edgeV a (.nat n)=some (.nat 1)) : ∃ e:Edge,a=encEdge e ∧ range n e := by
 obtain ⟨u,v,c,f,rfl,hu,hv,hf⟩:=edgeV_yes.mp h
 exact ⟨⟨u,v,c,f⟩,rfl,hu,hv,hf⟩
theorem edgesR_each {E n k}(h:edgesR E (.nat n) k=some (.nat 1)) :
 ∀ i, i<k → edgeV (get E i) (.nat n)=some (.nat 1) := by
 induction k with
 | zero=>intro i hi;omega
 | succ k ih=>
   rw [edgesR] at h
   cases he:edgeV (get E k) (.nat n) with
   | none=>simp [he] at h
   | some a=>
     simp only [he,Option.bind_some,pick_yes] at h
     intro i hi
     by_cases hki:i=k
     · subst i;simpa [h.1] using he
     · exact ih h.2 i (by omega)
theorem extract_list {xs:List Value}{n:Nat}
 (h:∀ a∈xs,∃ e:Edge,a=encEdge e ∧ range n e) :
 ∃ es:List Edge,xs=es.map encEdge ∧ ∀ e∈es,range n e := by
 induction xs with
 | nil=>exact ⟨[],rfl,by simp⟩
 | cons a xs ih=>
   obtain ⟨e,rfl,he⟩:=h a (by simp)
   obtain ⟨es,rfl,hes⟩:=ih (fun x hx=>h x (by simp [hx]))
   exact ⟨e::es,rfl,by intro a ha; rcases List.mem_cons.mp ha with rfl|h; exact he; exact hes a h⟩
theorem allEdges_extract {xs:List Value}{n:Nat}
 (h:program.value 5 [.tuple xs,.nat xs.length,.nat n]=some (.nat 1)) :
 ∃ es:List Edge,.tuple xs=encEdges es ∧ ∀ e∈es,range n e := by
 rw [allEdges_mean] at h
 have ha:=edgesR_each h
 have hh:∀ a∈xs,∃ e:Edge,a=encEdge e ∧ range n e := by
   intro a hm
   obtain ⟨i,hi,he⟩:=List.mem_iff_getElem.mp hm
   have z:=ha i hi
   simp [get_tuple,List.getElem?_eq_getElem hi,he] at z
   exact edgeV_extract z
 obtain ⟨es,rfl,he⟩:=extract_list hh
 exact ⟨es,rfl,he⟩
theorem take_next {α:Type}(xs:List α)(k:Nat)(hk:k<xs.length) :
 xs.take (k+1)=xs.take k++[xs[k]] := by
 induction xs generalizing k with
 | nil=>simp at hk
 | cons a xs ih=>
   cases k with
   | zero=>rfl
   | succ k=>simp only [List.take_succ_cons,List.getElem_cons_succ,List.cons_append,List.cons.injEq,true_and];exact ih k (by simpa using hk)
theorem get_edge (es:List Edge)(k:Nat)(hk:k<es.length) :
 get (encEdges es) k = encEdge es[k] := by
 simp [encEdges,List.getElem?_eq_getElem (by simpa using hk : k<(es.map encEdge).length)]
@[simp] theorem enc_get0 (e:Edge) : (getEvent (encEdge e) (.nat 0)).2=.nat e.u := rfl
@[simp] theorem enc_get1 (e:Edge) : (getEvent (encEdge e) (.nat 1)).2=.nat e.v := rfl
@[simp] theorem enc_get2 (e:Edge) : (getEvent (encEdge e) (.nat 2)).2=.nat e.cap := rfl
@[simp] theorem enc_get3 (e:Edge) : (getEvent (encEdge e) (.nat 3)).2=.nat e.flow := rfl
theorem enc_get (es:List Edge)(k:Nat)(hk:k<es.length) : (getEvent (encEdges es) (.nat k)).2=encEdge es[k] := get_edge es k hk
@[simp] theorem add_event (a b:Nat) : (primEvent .add (.nat a) (.nat b)).2=.nat (a+b) := rfl
@[simp] theorem digit_event (a b:Nat) : digit (.nat a) (.nat b)=.nat (Flow16.digit a b) := rfl
theorem pick_eq_nat (a b:Nat)(x y:Option Value) : pick (eqV (.nat a) (.nat b)) x y = if a=b then x else y := by simp [eqV,flag,pick]
theorem pick_lt_nat (a b:Nat)(x y:Option Value) : pick (ltV (.nat a) (.nat b)) x y = if a<b then x else y := by simp [ltV,flag,pick]
def endpoint (p:Bool)(e:Edge):Nat := if p then e.v else e.u
def accum (es:List Edge)(i:Nat)(p:Bool):Nat := sumBy es (fun e=>if endpoint p e=i then e.flow else 0)
theorem accum_out (es:List Edge)(i:Nat):accum es i false=outFlow es i := rfl
theorem accum_in (es:List Edge)(i:Nat):accum es i true=inFlow es i := rfl
theorem sum_mean (es:List Edge)(k i a:Nat)(p:Bool)(hk:k≤es.length) :
 program.value 8 [encEdges es,.nat k,.nat i,flag p,.nat a] = some (.nat (a+accum (es.take k) i p)) := by
 induction k generalizing a with
 | zero=>rw [sum_value,body_sum];simp [ev_if,ev_call,ev_loc,ev_lit,evs,eq_mean,eqV,flag,pick,accum]
 | succ k ih=>
   have hk':k<es.length:=by omega
   rw [sum_value,body_sum]
   simp only [ev_if,ev_loc,ev_call,ev_let,ev_prim,ev_lit,ev_get,evs,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ,eq_mean,pick_eq_nat,Nat.succ_ne_zero,ite_false,sub_one_succ]
   rw [enc_get es k hk']
   have hk0:k≤es.length:=by omega
   cases p with
   | false=>
     simp only [flag,Bool.false_eq_true,ite_false,enc_get0,enc_get3,pick_eq_nat] at ih ⊢
     by_cases h:es[k].u=i
     · simp only [h,ite_true,Option.bind_some,add_event]
       rw [ih (a+es[k].flow) hk0,take_next es k hk']
       simp only [accum,sumBy_append,sumBy_cons,sumBy_nil,endpoint,Bool.false_eq_true,ite_false,h,ite_true,Nat.add_zero,Option.some.injEq,Value.nat.injEq]
       omega
     · simp only [h,ite_false,Option.bind_some,add_event,Nat.add_zero]
       rw [ih a hk0,take_next es k hk']
       simp only [accum,sumBy_append,sumBy_cons,sumBy_nil,endpoint,Bool.false_eq_true,ite_false,h,Nat.add_zero]
   | true=>
     simp only [flag,Bool.true_eq,ite_true,enc_get1,enc_get3,pick_eq_nat] at ih ⊢
     by_cases h:es[k].v=i
     · simp only [h,ite_true,Option.bind_some,add_event]
       rw [ih (a+es[k].flow) hk0,take_next es k hk']
       simp only [accum,sumBy_append,sumBy_cons,sumBy_nil,endpoint,ite_true,h,Nat.add_zero,Option.some.injEq,Value.nat.injEq]
       omega
     · simp only [h,ite_false,Option.bind_some,add_event,Nat.add_zero]
       rw [ih a hk0,take_next es k hk']
       simp only [accum,sumBy_append,sumBy_cons,sumBy_nil,endpoint,ite_true,h,ite_false,Nat.add_zero]
theorem cut_mean (es:List Edge)(k cut a:Nat)(hk:k≤es.length) :
 program.value 6 [encEdges es,.nat k,.nat cut,.nat a] = some (.nat (a+cutCap (es.take k) cut)) := by
 induction k generalizing a with
 | zero=>rw [cutSum_value,body_cutSum];simp [ev_if,ev_call,ev_loc,ev_lit,evs,eq_mean,eqV,flag,pick]
 | succ k ih=>
   have hk':k<es.length:=by omega
   rw [cutSum_value,body_cutSum]
   simp only [ev_if,ev_loc,ev_call,ev_let,ev_prim,ev_lit,ev_get,evs,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ,eq_mean,pick_eq_nat,Nat.succ_ne_zero,ite_false,sub_one_succ]
   simp only [enc_get es k hk',enc_get0,enc_get1,enc_get2,bit_mean,digit_event,Option.bind_some,eq_mean,pick_eq_nat,Flow16.digit_one_iff,Flow16.digit_zero_iff]
   have hk0:k≤es.length:=by omega
   cases hu:side cut es[k].u <;> cases hv:side cut es[k].v
   all_goals
    simp only [hu,hv,Bool.false_eq_true,Bool.true_eq_false,ite_false,ite_true,Option.bind_some,add_event,Nat.add_zero]
    rw [ih _ hk0,take_next es k hk']
    simp only [cutCap,sumBy_append,sumBy_cons,sumBy_nil,goes,hu,hv,Bool.not_false,Bool.not_true,Bool.and_false,Bool.false_and,Bool.true_and,Bool.false_eq_true,Bool.true_eq_false,ite_false,ite_true,Nat.add_zero,Option.some.injEq,Value.nat.injEq]
    try omega
end LoomE4.FlowShelf
