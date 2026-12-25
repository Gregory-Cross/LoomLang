import LoomE4.Rules
namespace LoomE4.Refute
/-- A sufficient ordinary source grant follows from an exact Returns proof. -/
theorem enough_of_Returns {P:Program}{x v:Value}{p cap:Pair}
 (hr:Returns P x v p)(hc:p≤cap):
 ∃ o,Runs P none x cap o ∧ o.result=.returned v ∧ total o.trace=p:=by
 obtain ⟨o,ho,_,he,_⟩:=hr cap
 obtain ⟨hv,hp,_⟩:=he hc
 exact ⟨o,ho,hv,hp⟩

/-- Even an insufficient ordinary grant cannot yield a prefix paid above
the exact normal price, hence not above its proven cap. This is a source
theorem about the ordinary schedule, not a host-limit experiment. -/
theorem every_price_of_Returns {P:Program}{x v:Value}{p cap:Pair}
 (hr:Returns P x v p)(hc:p≤cap)(k:Pair)(o:Outcome)(ho:Runs P none x k o):
 total o.trace≤cap:=by
 obtain ⟨o',ho',hu,hyes,hno⟩:=hr k
 have he:=hu o ho
 subst o'
 by_cases hk:p≤k
 · have ht:total o.trace=p:=(hyes hk).2.1
   rw [ht]
   exact hc
 · obtain ⟨r,he,_⟩:=hno hk
   have hb:total o.trace≤p:=(refused_below_price ho he hr.price).1
   exact ⟨Nat.le_trans hb.1 hc.1,Nat.le_trans hb.2 hc.2⟩
#print axioms enough_of_Returns
#print axioms every_price_of_Returns
end LoomE4.Refute
