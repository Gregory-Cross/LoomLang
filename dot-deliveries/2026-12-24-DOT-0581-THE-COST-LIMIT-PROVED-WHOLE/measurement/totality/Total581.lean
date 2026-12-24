import Shelf4.Prime.Tree
import LoomE4.Admission
namespace LoomE4.ShelfPrime
set_option maxRecDepth 50000
set_option maxHeartbeats 8000000

def noGuard581 : Value := .case ⟨"truth",2⟩ 0 (.tuple [])
def yesGuard581 : Value := .case ⟨"truth",2⟩ 1 (.tuple [])
def Safe (o : Option Value) : Prop := o=some noGuard581 ∨ o=some yesGuard581 ∨ o=some .none

theorem safe_no : Safe (some noGuard581) := .inl rfl
theorem safe_yes : Safe (some yesGuard581) := .inr (.inl rfl)
theorem safe_none : Safe (some .none) := .inr (.inr rfl)

theorem safe_test (i j k : Nat) (x y : Value) (a b : Option Value)
    (ha : Safe a) (hb : Safe b) : Safe (test i j k x y a b) := by
  cases x <;> cases y <;> simp [test,ha,hb,safe_none]
  split <;> assumption

theorem safe_cmp (x y : Value) (a b c : Option Value)
    (ha : Safe a) (hb : Safe b) (hc : Safe c) : Safe (cmp x y a b c) := by
  cases x <;> cases y <;> simp [cmp,ha,hb,hc,safe_none]
  split
  · exact ha
  · split <;> assumption

theorem safe_guard (o a b : Option Value) (ho : Safe o) (ha : Safe a) (hb : Safe b) :
    Safe (o.bind fun w=>onCase ⟨"truth",2⟩ w fun _ j=>if 0=j then a else if 1=j then b else none) := by
  rcases ho with h|h|h
  · rw [h]; simpa [noGuard581,onCase] using ha
  · rw [h]; simpa [yesGuard581,onCase] using hb
  · rw [h]; exact safe_none

theorem rows_total
    (n lim g : Nat) (fs : List Value) (i prev acc : Nat)
    (hn : 1<n) (hg : g<n) (ha : acc≤lim)
    (hf : Value.allOk program fs=true)
    (child : ∀ q c, q<n → c.ok program=true → Safe (program.value 5 [.nat q,c])) :
    Safe (program.value 4 [.nat n,.nat lim,.nat g,.tuple fs,.nat i,.nat prev,.nat acc,.nat fs.length]) := by
  rw [rows_def,rowsBody,Generated.body_rows]
  read
  simp only [test_nat,cmp_nat,tag_lt,tag_eq,tag_gt,tag_le,tag_ne,tag_ge,add_nat,sub_nat]
  by_cases hi:i<fs.length
  · simp only [hi,Nat.ne_of_lt hi,ite_true,ite_false]
    have hw : (getEvent (.tuple fs) (.nat i)).2=fs[i] := by rw [get_nat,List.getElem?_eq_getElem hi];rfl
    rw [hw]
    have hwok : fs[i].ok program=true := Value.allOk_iff.1 hf _ (List.getElem_mem hi)
    generalize fs[i]=w at hwok ⊢
    cases w with
    | nat a=>exact safe_none
    | case c j v=>exact safe_none
    | tuple vs=>
      simp only [lengthEvent,test_nat,tag_eq]
      by_cases hv : vs.length=4
      · obtain ⟨q,k,t,c,rfl⟩ : ∃ q k t c,vs=[q,k,t,c] := by
          rcases vs with _ | ⟨q, _ | ⟨k, _ | ⟨t, _ | ⟨c, _ | ⟨w, vs⟩⟩⟩⟩⟩ <;> simp at hv ⊢
        simp only [List.length_cons,List.length_nil,Nat.reduceAdd,ite_true,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some]
        have hc : c.ok program=true := Value.allOk_iff.1 hwok _ (by simp)
        cases q with
        | nat q=>
          simp only [test_nat,tag_ge]
          cases k with
          | nat k=>
            simp only [test_nat,tag_ge]
            cases t with
            | nat t=>
              simp only [test_nat,tag_ge,tag_gt,tag_lt,tag_le,tag_eq,Nat.zero_le,ite_true]
              by_cases hq:prev<q
              · simp only [hq,ite_true]
                by_cases hqn:q<n
                · simp only [hqn,ite_true]
                  by_cases hk:0<k
                  · simp only [hk,ite_true]
                    by_cases hkl:k≤lim
                    · simp only [hkl,ite_true]
                      by_cases ht:0<t
                      · simp only [ht,ite_true]
                        by_cases htl:t≤lim
                        · simp only [htl,ite_true,mul_value,Option.bind_some,test_nat,tag_eq]
                          by_cases hprod:q*t=lim
                          · simp only [hprod,ite_true]
                            have hchild := child q c hqn hc
                            rcases hchild with hchild|hchild|hchild
                            · rw [hchild]; exact safe_no
                            · rw [hchild]
                              simp only [Option.bind_some,yesGuard581,onCase,ite_true,ite_false,Nat.reduceEqDiff,pow_value hg hn,test_nat,tag_ne]
                              by_cases hp:g^t%n ≠ 1
                              · simp only [hp,ite_true,prod_value lim acc q k ha (by omega),Option.bind_some,test_nat,tag_gt]
                                by_cases hcap:0<capped lim acc q k
                                · simp only [hcap,ite_true]
                                  rw [if_pos hp]
                                  have hacc : capped lim acc q k≤lim := by unfold capped; split <;> omega
                                  exact rows_total n lim g fs (i+1) q _ hn hg hacc hf child
                                · simp only [hcap,ite_false]; rw [if_pos hp]; exact safe_no
                              · simp only [hp,ite_false]; exact safe_no
                            · rw [hchild]; exact safe_none
                          · simp only [hprod,ite_false]; exact safe_no
                        · simp only [htl,ite_false]; exact safe_no
                      · simp only [ht,ite_false]; exact safe_no
                    · simp only [hkl,ite_false]; exact safe_no
                  · simp only [hk,ite_false]; exact safe_no
                · simp only [hqn,ite_false]; exact safe_no
              · simp only [hq,ite_false]; exact safe_no
            | tuple ts=>simp [test,tag_ge,safe_none,Nat.zero_le]
            | case cc j v=>simp [test,tag_ge,safe_none,Nat.zero_le]
          | tuple ks=>simp [test,tag_ge,safe_none,Nat.zero_le]
          | case cc j v=>simp [test,tag_ge,safe_none,Nat.zero_le]
        | tuple qs=>exact safe_none
        | case cc j v=>exact safe_none
      · simp only [hv,ite_false]; exact safe_no
  · simp only [hi,ite_false]
    split
    · split
      · exact safe_no
      · split
        · exact safe_yes
        · exact safe_no
    · exact safe_no
termination_by fs.length-i

theorem prime_total (n : Nat) (c : Value) (hc : c.ok program = true) :
    Safe (program.value 5 [.nat n,c]) := by
  rw [prime_def,primeBody,Generated.body_prime]
  read
  simp only [test_nat,cmp_nat,tag_lt,tag_eq,tag_gt,tag_le,tag_ne,tag_ge,add_nat,sub_nat,Nat.zero_le,ite_true]
  by_cases hn : 1<n
  · simp only [hn,ite_true]
    cases c with
    | nat a=>exact safe_none
    | tuple xs=>exact safe_none
    | case ch j v=>
      by_cases hch:ch=⟨"pcert",2⟩
      · subst ch
        simp only [Value.ok,Bool.and_eq_true,Program.tagOk,decide_eq_true_eq] at hc
        have hj : j<2 := hc.1.2
        have hvok : v.ok program=true := hc.2
        simp only [onCase,ite_true]
        have hcases:j=0∨j=1:=by omega
        rcases hcases with rfl|rfl
        · simp only [ite_true]
          by_cases hh:n=2
          · simp only [hh,ite_true]
            exact safe_cmp _ _ _ _ _ safe_no safe_yes safe_no
          · simp only [hh,ite_false]; exact safe_no
        · simp only [Nat.reduceEqDiff,ite_false,ite_true]
          by_cases hn2:2<n
          · simp only [hn2,ite_true]
            cases v with
            | nat a=>exact safe_none
            | case ch i x=>exact safe_none
            | tuple vs=>
              simp only [lengthEvent,test_nat,tag_eq]
              by_cases hlen:vs.length=2
              · obtain ⟨g,fs,rfl⟩ : ∃ g fs,vs=[g,fs] := by
                  rcases vs with _ | ⟨g, _ | ⟨fs, _ | ⟨w,vs⟩⟩⟩ <;> simp at hlen ⊢
                simp only [List.length_cons,List.length_nil,Nat.reduceAdd,ite_true,get_first,get_second]
                have hfs : fs.ok program=true := Value.allOk_iff.1 hvok _ (by simp)
                cases g with
                | tuple gs=>exact safe_none
                | case c j v=>exact safe_none
                | nat g=>
                  simp only [test_nat,tag_ge,tag_gt,tag_lt,Nat.zero_le,ite_true]
                  by_cases hg1:1<g
                  · simp only [hg1,ite_true]
                    by_cases hgn:g<n
                    · simp only [hgn,ite_true]
                      cases fs with
                      | nat a=>exact safe_none
                      | case z j v=>exact safe_none
                      | tuple fs=>
                        simp only [lengthEvent,test_nat,tag_ge,tag_gt,Nat.zero_le,ite_true]
                        by_cases hfslen:0<fs.length
                        · simp only [hfslen,ite_true]
                          have hrow : Safe (program.value 4 [.nat n,.nat (n-1),.nat g,.tuple fs,.nat 0,.nat 1,.nat 1,.nat fs.length]) :=
                            rows_total n (n-1) g fs 0 1 1 hn hgn (by omega) hfs (fun q c hq hc=>prime_total q c hc)
                          apply safe_guard _ _ _ hrow safe_no
                          rw [pow_value hgn hn]
                          simp only [Option.bind_some]
                          exact safe_cmp _ _ _ _ _ safe_no safe_yes safe_no
                        · simp only [hfslen,ite_false]; exact safe_no
                    · simp only [hgn,ite_false]; exact safe_no
                  · simp only [hg1,ite_false]; exact safe_no
              · simp only [hlen,ite_false]; exact safe_no
          · simp only [hn2,ite_false]; exact safe_no
      · simp only [onCase,hch,ite_false]; exact safe_none
  · simp only [hn,ite_false]
    exact safe_no
termination_by n

def Defined581 (o : Option Value) : Prop := ∃ v, o=some v
theorem safe_defined {o : Option Value} (h : Safe o) : Defined581 o := by
  rcases h with h|h|h <;> exact ⟨_,h⟩

theorem defined_some (v : Value) : Defined581 (some v) := ⟨v,rfl⟩
theorem defined_test (i j k : Nat) (x y : Value) (a b : Option Value)
    (ha : Defined581 a) (hb : Defined581 b) : Defined581 (test i j k x y a b) := by
  cases x <;> cases y <;> simp [test,ha,hb,defined_some]
  split <;> assumption

theorem check_total (x : Value) (hx : x.ok program=true) :
    Defined581 (program.value 6 [x]) := by
  rw [Generated.check_value,Generated.body_check]
  read
  cases x with
  | nat n=>exact defined_some .none
  | case c j v=>exact defined_some .none
  | tuple xs=>
    simp only [lengthEvent,test_nat,tag_eq]
    by_cases hl:xs.length=2
    · obtain ⟨n,c,rfl⟩ : ∃ n c,xs=[n,c] := by
        rcases xs with _ | ⟨n, _ | ⟨c, _ | ⟨v,xs⟩⟩⟩ <;> simp at hl ⊢
      have hc : c.ok program=true := Value.allOk_iff.1 hx _ (by simp)
      simp only [List.length_cons,List.length_nil,Nat.reduceAdd,ite_true,get_first,get_second]
      cases n with
      | tuple vs=>exact defined_some .none
      | case ch j v=>exact defined_some .none
      | nat n=>
        simp only [test_nat,tag_ge,Nat.zero_le,ite_true]
        cases c with
        | nat a=>exact defined_some .none
        | tuple vs=>exact defined_some .none
        | case ch j v=>
          by_cases hch:ch=⟨"claim",3⟩
          · subst ch
            simp only [Value.ok,Bool.and_eq_true,Program.tagOk,decide_eq_true_eq] at hc
            have hj:j<3:=hc.1.2
            have hv:v.ok program=true:=hc.2
            simp only [onCase,ite_true]
            have hcases:j=0∨j=1∨j=2:=by omega
            rcases hcases with rfl|rfl|rfl
            · simp only [ite_true]
              have h := prime_total n v hv
              rcases h with h|h|h <;> rw [h]
              all_goals exact defined_some _
            · simp only [Nat.reduceEqDiff,ite_true,ite_false,test_nat,tag_gt]
              by_cases hn:1<n
              · simp only [hn,ite_true]
                cases v with
                | nat a=>exact defined_some .none
                | case ch j v=>exact defined_some .none
                | tuple vs=>
                  simp only [lengthEvent,test_nat,tag_eq]
                  by_cases hlen:vs.length=2
                  · obtain ⟨a,b,rfl⟩ : ∃ a b,vs=[a,b] := by
                      rcases vs with _ | ⟨a, _ | ⟨b, _ | ⟨w,vs⟩⟩⟩ <;> simp at hlen ⊢
                    simp only [List.length_cons,List.length_nil,Nat.reduceAdd,ite_true,get_first,get_second]
                    cases a with
                    | tuple as=>exact defined_some .none
                    | case ch j v=>exact defined_some .none
                    | nat a=>
                      simp only [test_nat,tag_ge,Nat.zero_le,ite_true]
                      cases b with
                      | tuple bs=>exact defined_some .none
                      | case ch j v=>exact defined_some .none
                      | nat b=>
                        simp only [test_nat,tag_ge,tag_gt,tag_lt,tag_eq,Nat.zero_le,ite_true,mul_value,Option.bind_some]
                        split
                        · split
                          · split
                            · split
                              · split <;> exact defined_some _
                              · exact defined_some _
                            · exact defined_some _
                          · exact defined_some _
                        · exact defined_some _
                  · simp only [hlen,ite_false]; exact defined_some _
              · simp only [hn,ite_false]; exact defined_some _
            · simp only [Nat.reduceEqDiff,ite_false,ite_true]
              exact defined_test _ _ _ _ _ _ _ (defined_some _) (defined_some _)
          · simp only [onCase,hch,ite_false]; exact defined_some .none
    · simp only [hl,ite_false]; exact defined_some _
theorem check_returns (x : Value) (hx : x.ok program=true) :
    ∃ v p, Returns program x v p := by
  obtain ⟨v,h⟩:=check_total x hx
  have hentry : program.value program.entry [x] = some v := h
  obtain ⟨p,hp⟩:=returns_of_value hentry
  exact ⟨v,p,hp⟩
#print axioms check_returns
#print axioms rows_total
#print axioms prime_total
#print axioms check_total
end LoomE4.ShelfPrime
