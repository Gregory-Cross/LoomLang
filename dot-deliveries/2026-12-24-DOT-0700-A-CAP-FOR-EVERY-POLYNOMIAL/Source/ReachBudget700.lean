import Graph692Candidate
import LoomE4.Allowance
namespace LoomE4.PolyCap700
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

def Budget (P:Program)(c:Control)(v:Value)(b:Pair):Prop :=
 ∃ p:Pair,p≤b ∧ ∀ k bal t,∃ t',Reach P none ⟨c,k,bal+p,t⟩ ⟨.ret v,k,bal,t'⟩

theorem weaken {P c v a b}(h:Budget P c v a)(hb:a≤b):Budget P c v b:=by
 obtain ⟨p,hp,hr⟩:=h
 exact ⟨p,⟨Nat.le_trans hp.1 hb.1,Nat.le_trans hp.2 hb.2⟩,hr⟩
theorem ret_budget (P:Program)(v:Value):Budget P (.ret v) v ⟨0,0⟩:=
 ⟨⟨0,0⟩,⟨Nat.le_refl _,Nat.le_refl _⟩,fun _ _ t=>⟨t,.refl _⟩⟩
theorem paid_budget {P c c' v s q B}
    (hp:∀ k,plan P c k=.pay s q c' k)(h:Budget P c' v B):
    Budget P c v (q.price+B):=by
 obtain ⟨p,hpB,h⟩:=h
 refine ⟨q.price+p,⟨Nat.add_le_add_left hpB.1 _,Nat.add_le_add_left hpB.2 _⟩,fun k b t=>?_⟩
 obtain ⟨t₁,h₁⟩:=reach_paid (b:=b+p) (t:=t) (hp k)
 obtain ⟨t₂,h₂⟩:=h k b t₁
 exact ⟨t₂,by rw [Pair.split];exact h₁.trans h₂⟩
theorem moved_budget {P c c' v B}
    (hp:∀ k,plan P c k=.move c' k)(h:Budget P c' v B):
    Budget P c v B:=by
 obtain ⟨p,hpB,h⟩:=h
 exact ⟨p,hpB,fun k b t=>(h k b t).imp fun _ h=>reach_move (hp k) h⟩
theorem two_budget {P c c₁ c₂ f w v A B}
    (hp:∀ k,plan P c k=.move c₁ (f::k))
    (hf:∀ k,plan P (.ret w) (f::k)=.move c₂ k)
    (h₁:Budget P c₁ w A)(h₂:Budget P c₂ v B):
    Budget P c v (A+B):=by
 obtain ⟨p,hpA,h₁⟩:=h₁
 obtain ⟨q,hqB,h₂⟩:=h₂
 refine ⟨p+q,⟨Nat.add_le_add hpA.1 hqB.1,Nat.add_le_add hpA.2 hqB.2⟩,fun k b t=>?_⟩
 obtain ⟨t₁,r₁⟩:=h₁ (f::k) (b+q) t
 obtain ⟨t₂,r₂⟩:=h₂ k b t₁
 exact ⟨t₂,by rw [Pair.split];exact reach_move (hp k) (r₁.trans (reach_move (hf k) r₂))⟩

/-- Generic actual metering join: a proved entry budget yields a returning
ordinary trace at some exact price below it. No physical host claim. -/
theorem budget_returns {P x v B}(h:Budget P (.enter x) v B):
    ∃ p, p≤B ∧ Returns P x v p:=by
 obtain ⟨p,hp,h⟩:=h
 obtain ⟨t,hr⟩:=h [] ⟨0,0⟩ []
 have hR:Runs P none x (⟨0,0⟩+p) ⟨.returned v,⟨0,0⟩,t⟩:=⟨_,hr,rfl⟩
 have hb:=account hR
 have he:total t=p:=by
   apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] at hb ⊢
   · exact hb.1.symm
   · exact hb.2.symm
 have hbeh:=behaves_of_finished hR rfl
 change Returns P x v (total t) at hbeh
 rw [he] at hbeh
 exact ⟨p,hp,hbeh⟩
#print axioms paid_budget
#print axioms moved_budget
#print axioms two_budget
#print axioms budget_returns
end LoomE4.PolyCap700
