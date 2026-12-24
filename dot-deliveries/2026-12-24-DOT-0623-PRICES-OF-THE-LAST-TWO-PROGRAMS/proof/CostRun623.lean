import LoomE4.Rules
namespace LoomE4.Price623
def NextMiss (f:Nat→Option α) (a b:Nat):Prop := a=b+1 ∧ f b=none
theorem accGap (f:Nat→Option α)(k:Nat)(v:α)(hv:f k=some v)(d n:Nat)(he:n+d=k):Acc (NextMiss f) n := by
 induction d generalizing n with
 | zero =>
   apply Acc.intro n
   intro a ha
   obtain ⟨_,hm⟩:=ha
   have h:n=k:=by omega
   rw [h,hv] at hm
   contradiction
 | succ d ih =>
   apply Acc.intro n
   intro a ha
   obtain ⟨rfl,_⟩:=ha
   exact ih (n+1) (by omega)
theorem accAt (f:Nat→Option α)(n k:Nat)(hk:n≤k)(v:α)(hv:f k=some v):Acc (NextMiss f) n :=
 accGap f k v hv (k-n) n (by omega)
def Domain (f:Nat→Option α) := {n:Nat // ∃ k v,n≤k∧f k=some v}
theorem liftAcc (f:Nat→Option α)(a:Nat)(ha:Acc (NextMiss f) a):
 ∀ x:Domain f,x.val=a→Acc (fun u v:Domain f=>NextMiss f u.val v.val) x := by
 induction ha with
 | intro a h ih =>
   intro x hx
   apply Acc.intro x
   intro y hr
   exact ih y.val (by simpa [hx] using hr) y rfl
theorem wfDomain (f:Nat→Option α):WellFounded (fun u v:Domain f=>NextMiss f u.val v.val) := by
 constructor
 intro x
 obtain ⟨k,v,hk,hv⟩:=x.property
 exact liftAcc f x.val (accAt f x.val k hk v hv) x rfl
def advance (f:Nat→Option α)(x:Domain f)(h:f x.val=none):Domain f := by
 refine ⟨x.val+1,?_⟩
 obtain ⟨k,v,hk,hv⟩:=x.property
 have hn:x.val≠k:=by intro e;rw [e,hv] at h;contradiction
 exact ⟨k,v,by omega,hv⟩
def seek (f:Nat→Option α)(x:Domain f):{p:Nat×α // f p.1=some p.2} :=
 (wfDomain f).fix (C:=fun _=>{p:Nat×α // f p.1=some p.2}) (fun y rec=>match e:f y.val with
 | some v=>⟨(y.val,v),e⟩
 | none=>rec (advance f y e) ⟨rfl,e⟩) x
def toy (n:Nat):Option Nat:=if n=5 then some 42 else none
def toySearch : Nat := (seek toy ⟨0,5,42,by decide,rfl⟩).val.2
#eval toySearch


-- Unmetered, tail-recursive quote sum. No event history and no finite grant
-- are needed to compute the exact intrinsic pair.
def costFor (P:Program):Nat→Control→List Frame→Pair→Option (End×Pair)
 | 0,_,_,_=>none
 | n+1,c,k,acc=>
   match plan P c k with
   | .halt e=>some (e,acc)
   | .move c' k'=>costFor P n c' k' acc
   | .pay _ q c' k'=>costFor P n c' k' (acc+q.price)
theorem costMore {P c k acc o}(n extra:Nat)(h:costFor P n c k acc=some o):
 costFor P (n+extra) c k acc=some o := by
 induction n generalizing c k acc with
 | zero=>cases h
 | succ n ih=>
   rw [costFor] at h
   rw [show n+1+extra=n+extra+1 by omega,costFor]
   cases hp:plan P c k <;> simp only [hp] at h ⊢
   · exact ih h
   · exact ih h
   · exact h
theorem finiteFuel {P σ c o} (h:Ends P σ c o):∃ n,runFor P σ n c=some o := by
 obtain ⟨last,hr,hs⟩:=h
 induction hr with
 | refl c=>exact ⟨1,by simp [runFor,hs]⟩
 | step hgo _ ih=>
   obtain ⟨n,hn⟩:=ih hs
   exact ⟨n+1,by simp [runFor,hgo,hn]⟩
theorem payStopCut {s q c k bal trace o} (h:pay none s q c k bal trace=.stop o):o.result.isCut=true := by
 unfold pay at h
 simp [Schedule.hits] at h
 split at h
 · cases h;rfl
 · split at h
   · cases h;rfl
   · contradiction
theorem cost_of_finished {P c o}(n:Nat)(h:runFor P none n c=some o)(hf:o.result.finished=true):
 costFor P n c.control c.stack (total c.trace)=some (o.result,total o.trace) := by
 induction n generalizing c with
 | zero=>cases h
 | succ n ih=>
   simp only [runFor,step,costFor] at h ⊢
   cases hp:plan P c.control c.stack with
   | halt e=>
     simp [hp] at h ⊢
     subst o;exact ⟨rfl,rfl⟩
   | move c' k'=>
     simp only [hp] at h ⊢
     exact ih h
   | pay s q c' k'=>
     simp only [hp] at h ⊢
     cases hpay:pay none s q c' k' c.bal c.trace with
     | stop o'=>
       simp only [hpay,Option.some.injEq] at h
       subst o'
       have hc:=payStopCut hpay
       cases he:o.result <;> simp [he,End.finished,End.isCut] at hc hf
     | go next=>
       simp only [hpay] at h
       obtain ⟨_,_,he⟩:=pay_go hpay
       have hi:=ih h
       rw [he] at hi
       exact hi

def trial (P:Program)(x:Value)(i:Nat):Option (End×Pair) :=
 costFor P (2^i) (.enter x) [] ⟨0,0⟩
theorem base_le_pow (n:Nat):n≤2^n := by
 induction n with
 | zero=>decide
 | succ n ih=>rw [Nat.pow_succ];have h:0<2^n:=Nat.two_pow_pos _;omega
theorem trialExists (P:Program)(x:Value)(v:Value)(p:Pair)(h:Returns P x v p):
 ∃ i y,0≤i∧trial P x i=some y := by
 obtain ⟨o,hr,_,ha,_⟩:=h p
 obtain ⟨he,hbill,_⟩:=ha ⟨Nat.le_refl _,Nat.le_refl _⟩
 have hf:o.result.finished=true:=by rw [he];rfl
 obtain ⟨n,hn⟩:=finiteFuel hr
 have hh:=cost_of_finished n hn hf
 change costFor P n (.enter x) [] ⟨0,0⟩=some (o.result,total o.trace) at hh
 have hm:n≤2^n:=base_le_pow n
 have hc:=costMore n (2^n-n) hh
 rw [show n+(2^n-n)=2^n by omega,he,hbill] at hc
 exact ⟨n,(.returned v,p),Nat.zero_le _,hc⟩
theorem trialSame {P x i j a b}(ha:trial P x i=some a)(hb:trial P x j=some b):a=b := by
 unfold trial at ha hb
 rcases Nat.le_total (2^i) (2^j) with h|h
 · have h' := costMore (2^i) (2^j-2^i) ha
   rw [show 2^i+(2^j-2^i)=2^j by omega,hb] at h'
   exact (Option.some.inj h').symm
 · have h' := costMore (2^j) (2^i-2^j) hb
   rw [show 2^j+(2^i-2^j)=2^i by omega,ha] at h'
   exact Option.some.inj h'
def exact (P:Program)(x:Value)(h:∃ v p,Returns P x v p):End×Pair :=
 (seek (trial P x) ⟨0,by obtain ⟨v,p,hp⟩:=h; exact trialExists P x v p hp⟩).val.2
theorem exact_eq (P:Program)(x:Value)(h:∃ v p,Returns P x v p)(v:Value)(p:Pair)(hp:Returns P x v p):
 exact P x h=(.returned v,p) := by
 have hseek := (seek (trial P x) ⟨0,by obtain ⟨v,p,hp⟩:=h;exact trialExists P x v p hp⟩).property
 obtain ⟨o,hr,_,ha,_⟩:=hp p
 obtain ⟨he,hbill,_⟩:=ha ⟨Nat.le_refl _,Nat.le_refl _⟩
 have hf:o.result.finished=true:=by rw [he];rfl
 obtain ⟨n,hn⟩:=finiteFuel hr
 have hh:=cost_of_finished n hn hf
 change costFor P n (.enter x) [] ⟨0,0⟩=some (o.result,total o.trace) at hh
 have hc:=costMore n (2^n-n) hh
 rw [show n+(2^n-n)=2^n by have :=base_le_pow n;omega,he,hbill] at hc
 exact trialSame hseek hc
theorem exact_returns (P:Program)(x:Value)(h:∃ v p,Returns P x v p):
 ∃ v, Returns P x v (exact P x h).2 := by
 have hh:=h
 obtain ⟨v,p,hp⟩:=hh
 rw [exact_eq P x h v p hp]
 exact ⟨v,hp⟩
#print axioms seek
#print axioms cost_of_finished
#print axioms exact_eq
#print axioms exact_returns
end LoomE4.Price623
