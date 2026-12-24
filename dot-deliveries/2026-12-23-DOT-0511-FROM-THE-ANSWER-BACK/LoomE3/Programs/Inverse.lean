import LoomE3.Programs.Loop

/- Success inversion in the reference abstract evaluator. `Parts` is one-layer
explanation of an expression result; the machine's waiting frames decompose a
return into constituent exact Computations. -/
namespace LoomE3.Inverse

abbrev Eval (P : Program) (env : List Value) (e : Expr) (v : Value) : Prop :=
  ∃ p, Computes P env e v p
inductive Args (P : Program) (env : List Value) : List Expr → List Value → Prop
  | nil : Args P env [] []
  | cons {e es v vs} : Eval P env e v → Args P env es vs → Args P env (e::es) (v::vs)

theorem args_obtains {P env es vs} (h : Args P env es vs) : ∃ p, Obtains P env es vs p := by
  induction h with
  | nil => exact ⟨_,obtains_nil⟩
  | cons he hs ih =>
    obtain ⟨p,hp⟩ := he
    obtain ⟨q,hq⟩ := ih
    exact ⟨_,obtains_cons hp hq⟩

/-- Proof of a callee's selected body (the full head, not just an argument). -/
inductive BodyResult (P : Program) : Nat → List Value → Value → Prop
  | plain {f args d e v} : P.defs[f]?=some d → d.body=.plain e → Eval P args e v → BodyResult P f args v
  | ruled {f args d rs bs e v} : P.defs[f]?=some d → d.body=.ruled rs →
      firstMatch rs args=some (bs,e) → Eval P bs e v → BodyResult P f args v

inductive Tail (P : Program) : Control → Value → Prop
  | ret (v) : Tail P (.ret v) v
  | transfer {f args v} : BodyResult P f args v → Tail P (.transfer f args) v

inductive Selected (P : Program) (env : List Value) (c : Choice) (arms : List (Nat × Expr)) (els : Option Expr) : Value → Value → Prop
  | body {v env' e w} : analyse env c arms els v=some (.eval env' e) → Eval P env' e w → Selected P env c arms els v w
  | outside {v} : analyse env c arms els v=some (.ret Value.none) → Selected P env c arms els v Value.none

inductive Children (P : Program) (env : List Value) (op : Op) (done : List Value) (es : List Expr) (v : Value) : Prop
  | mk {vs q c} : Args P env es vs → op.event (done++vs)=some (q,c) → Tail P c v → Children P env op done es v

inductive Parts (P : Program) (env : List Value) : Expr → Value → Prop
  | loc {s i v} : env[i]?=some v → Parts P env (.loc s i) v
  | lit (s v) : Parts P env (.lit s v) v
  | letIn {s a b u v} : Eval P env a u → Eval P (u::env) b v → Parts P env (.letIn s a b) v
  | analysis {s e c arms els u v} : Eval P env e u → Selected P env c arms els u v → Parts P env (.caseOf s e c arms els) v
  | operands {e s op es v} : e.children=some (s,op,es) → Children P env op [] es v → Parts P env e v

/-- A successful transfer already has a priced body computation. -/
theorem tail_run {P c v} (h : Tail P c v) : ∃ p, ∀ k b t, ∃ t', Reach P none ⟨c,k,b+p,t⟩ ⟨.ret v,k,b,t'⟩ := by
  cases h with
  | ret v => exact ⟨⟨0,0⟩,fun k b t=>⟨t,.refl _⟩⟩
  | transfer h =>
    cases h with
    | plain hd hb he =>
      obtain ⟨p,hp⟩ := he
      refine ⟨p,?_⟩
      intro k b t
      obtain ⟨t',ht⟩ := hp k b t
      exact ⟨t',reach_move (by simp only [plan,hd,hb]) ht⟩
    | ruled hd hb hm he =>
      obtain ⟨p,hp⟩ := he
      refine ⟨p,?_⟩
      intro k b t
      obtain ⟨t',ht⟩ := hp k b t
      exact ⟨t',reach_move (by simp only [plan,hd,hb,hm]) ht⟩

/-- One-layer witnesses compose into exact priced computations. -/
theorem parts_compute {P env e v} (h : Parts P env e v) : Eval P env e v := by
  cases h with
  | loc h => exact ⟨_,computes_loc h⟩
  | lit => exact ⟨_,computes_lit⟩
  | letIn ha hb => obtain ⟨p,hp⟩ := ha; obtain ⟨q,hq⟩ := hb; exact ⟨_,computes_let hp hq⟩
  | analysis hs h =>
    obtain ⟨p,hp⟩ := hs
    cases h with
    | body ha hb => obtain ⟨q,hq⟩ := hb; exact ⟨_,computes_caseOf hp ha hq⟩
    | outside ha => exact ⟨_,computes_caseOf_outside hp ha⟩
  | @operands e s op es v he hc =>
    cases hc with
    | @mk vs qt ct hvs hq htail =>
      obtain ⟨p,hp⟩ := args_obtains hvs
      obtain ⟨r,hr⟩ := tail_run htail
      simp only [List.nil_append] at hq
      refine ⟨(p+qt.price)+r,?_⟩
      intro k b t
      rw [Pair.split]
      obtain ⟨t₁,h₁⟩ := obtains_event (s:=s) hp hq k (b+r) t
      obtain ⟨t₂,h₂⟩ := hr k b t₁
      refine ⟨t₂,reach_move ?_ (h₁.trans h₂)⟩
      cases e <;> simp [Expr.children] at he
      all_goals obtain ⟨rfl,rfl,rfl⟩ := he; rfl

/-- The machine control has a one-layer result explained by already obtained children. -/
inductive ControlParts (P : Program) : Control → Value → Prop
  | eval {env e v} : Parts P env e v → ControlParts P (.eval env e) v
  | ret (v) : ControlParts P (.ret v) v
  | obtain {env s op done es v} : Children P env op done es v → ControlParts P (.obtain env s op done es) v
  | transfer {f vs v} : BodyResult P f vs v → ControlParts P (.transfer f vs) v
  | enter {x v} : BodyResult P P.entry [x] v → ControlParts P (.enter x) v

inductive FrameParts (P : Program) : Frame → Value → Value → Prop
  | letBody {env e u v} : Eval P (u::env) e v → FrameParts P (.letBody env e) u v
  | child {env s op done es u v} : Children P env op (done++[u]) es v → FrameParts P (.child env s op done es) u v
  | arms {env c arms els u v} : Selected P env c arms els u v → FrameParts P (.arms env c arms els) u v

inductive StackParts (P : Program) : List Frame → Value → Value → Prop
  | nil (v) : StackParts P [] v v
  | cons {f k u w v} : FrameParts P f u w → StackParts P k w v → StackParts P (f::k) u v

def Explains (P : Program) (c : Control) (k : List Frame) (v : Value) : Prop :=
  ∃ u, ControlParts P c u ∧ StackParts P k u v

def next (p : Plan) : Option (Control × List Frame) :=
  match p with | .move c k | .pay _ _ c k => some (c,k) | .halt _ => none

/-- Analysis' only immediate returned value is admitted none. -/
theorem analyse_ret {env c arms els v w} (h : analyse env c arms els v=some (.ret w)) : w=Value.none := by
  cases v with
  | nat => simpa [analyse] using h.symm
  | tuple => simpa [analyse] using h.symm
  | case c' j v =>
    by_cases hc : c'=c
    · simp [analyse,hc] at h
      cases ha : findArm j arms <;> cases els <;> simp_all
    · simpa [analyse,hc] using h.symm

/-- Priced operations either return a value or transfer to a callee. -/
theorem event_kind {op : Op} {vs : List Value} {q : Quote} {c : Control} (h : op.event vs=some (q,c)) :
    (∃ w, c=.ret w) ∨ (∃ f args, c=.transfer f args) := by
  unfold Op.event at h
  cases hp : op.priced vs with
  | none => simp [hp] at h
  | some qc =>
    rcases qc with ⟨qq,cc⟩
    simp [hp] at h
    obtain ⟨rfl,rfl⟩ := h
    unfold Op.priced at hp
    split at hp <;> simp at hp
    all_goals first | exact .inl ⟨_,hp.2.symm⟩ | exact .inr ⟨_,_,hp.2.symm⟩

/-- Reassemble a prior machine configuration from the next one's explanation. -/
theorem plan_back {P c k c' k' v} (h : next (plan P c k)=some (c',k'))
    (he : Explains P c' k' v) : Explains P c k v := by
  obtain ⟨u,hu,hk⟩ := he
  cases c with
  | enter x =>
    simp [plan,next] at h; obtain ⟨rfl,rfl⟩ := h
    cases hu with | transfer hb => exact ⟨u,.enter hb,hk⟩
  | eval env e =>
    cases e with
    | loc s i =>
      simp only [plan] at h; split at h
      · rename_i w hw
        simp [next] at h; obtain ⟨rfl,rfl⟩ := h
        cases hu; exact ⟨_,.eval (.loc hw),hk⟩
      · simp [next] at h
    | lit s w =>
      simp [plan,next] at h; obtain ⟨rfl,rfl⟩ := h
      cases hu; exact ⟨_,.eval (.lit _ _),hk⟩
    | letIn s a b =>
      simp [plan,next] at h; obtain ⟨rfl,rfl⟩ := h
      cases hu with | eval hp =>
        cases hk with | cons hf hk =>
          cases hf with | letBody hb => exact ⟨_,.eval (.letIn (parts_compute hp) hb),hk⟩
    | caseOf s a ch bs els =>
      simp [plan,next] at h; obtain ⟨rfl,rfl⟩ := h
      cases hu with | eval hp =>
        cases hk with | cons hf hk =>
          cases hf with | arms ha => exact ⟨_,.eval (.analysis (parts_compute hp) ha),hk⟩
    | call s f es =>
      simp [plan,next] at h; obtain ⟨rfl,rfl⟩ := h
      cases hu with | obtain hc => exact ⟨_,.eval (.operands rfl hc),hk⟩
    | tup s es =>
      simp [plan,next] at h; obtain ⟨rfl,rfl⟩ := h
      cases hu with | obtain hc => exact ⟨_,.eval (.operands rfl hc),hk⟩
    | cas s ch j a =>
      simp [plan,next] at h; obtain ⟨rfl,rfl⟩ := h
      cases hu with | obtain hc => exact ⟨_,.eval (.operands rfl hc),hk⟩
    | prim s op l r =>
      simp [plan,next] at h; obtain ⟨rfl,rfl⟩ := h
      cases hu with | obtain hc => exact ⟨_,.eval (.operands rfl hc),hk⟩
    | len s a =>
      simp [plan,next] at h; obtain ⟨rfl,rfl⟩ := h
      cases hu with | obtain hc => exact ⟨_,.eval (.operands rfl hc),hk⟩
    | get s a i =>
      simp [plan,next] at h; obtain ⟨rfl,rfl⟩ := h
      cases hu with | obtain hc => exact ⟨_,.eval (.operands rfl hc),hk⟩
  | obtain env s op done es =>
    cases es with
    | cons a es =>
      simp [plan,next] at h; obtain ⟨rfl,rfl⟩ := h
      cases hu with | eval hp =>
        cases hk with | cons hf hk =>
          cases hf with | child hc =>
            cases hc with | @mk vs qt ct hs he ht =>
              refine ⟨_,.obtain (.mk (q:=qt) (.cons (parts_compute hp) hs) ?_ ht),hk⟩
              simpa [List.append_assoc] using he
    | nil =>
      simp only [plan] at h; split at h
      · rename_i q cc hh
        simp [next] at h; obtain ⟨rfl,rfl⟩ := h
        have htail : Tail P cc u := by
          rcases event_kind hh with ⟨w,rfl⟩ | ⟨f,args,rfl⟩
          · cases hu; exact .ret _
          · cases hu with | transfer hb => exact .transfer hb
        exact ⟨_,.obtain (.mk .nil (by simpa using hh) htail),hk⟩
      · simp [next] at h
  | transfer f vs =>
    simp only [plan] at h
    split at h
    · simp [next] at h
    · rename_i d hd
      split at h
      · rename_i e hb
        simp [next] at h; obtain ⟨rfl,rfl⟩ := h
        cases hu with | eval hp => exact ⟨_,.transfer (.plain hd hb (parts_compute hp)),hk⟩
      · rename_i rs hb
        split at h
        · rename_i bs e hm
          simp [next] at h; obtain ⟨rfl,rfl⟩ := h
          cases hu with | eval hp => exact ⟨_,.transfer (.ruled hd hb hm (parts_compute hp)),hk⟩
        · simp [next] at h
  | ret w =>
    cases k with
    | nil => simp [plan,next] at h
    | cons f k =>
      cases f with
      | letBody env e =>
        simp [plan,next] at h; obtain ⟨rfl,rfl⟩ := h
        cases hu with | eval hp => exact ⟨_,.ret _,.cons (.letBody (parts_compute hp)) hk⟩
      | child env s op done es =>
        simp [plan,next] at h; obtain ⟨rfl,rfl⟩ := h
        cases hu with | obtain hp => exact ⟨_,.ret _,.cons (.child hp) hk⟩
      | arms env ch bs els =>
        simp only [plan] at h; split at h
        · rename_i cc ha
          simp [next] at h; obtain ⟨rfl,rfl⟩ := h
          cases cc with
          | eval env' e => cases hu with | eval hp => exact ⟨_,.ret _,.cons (.arms (.body ha (parts_compute hp))) hk⟩
          | ret w' =>
            have hw := analyse_ret ha; subst w'
            cases hu; exact ⟨_,.ret _,.cons (.arms (.outside ha)) hk⟩
          | _ => cases w <;> simp_all [analyse] <;> split at ha <;> simp_all <;> split at ha <;> simp_all
        · simp [next] at h

/-- A continuing paid or free step has exactly the plan's control and stack. -/
theorem step_next {P c d} (h : step P none c=.go d) : next (plan P c.control c.stack)=some (d.control,d.stack) := by
  unfold step at h; split at h
  · rename_i cc kk hh
    cases h; simp [next,hh]
  · rename_i s q cc kk hh
    unfold pay at h
    simp [Schedule.hits] at h
    split at h <;> try contradiction
    split at h <;> try contradiction
    cases h; simp [next,hh]
  · contradiction

/-- Explanation moves backwards along any actual successful prefix. -/
theorem reach_back {P c d v} (h : Reach P none c d) (he : Explains P d.control d.stack v) : Explains P c.control c.stack v := by
  induction h with
  | refl => exact he
  | step hs hr ih => exact plan_back (step_next hs) (ih he)

/-- A successful arbitrary computation has one-layer constituent witnesses. -/
theorem invert {P env e v p} (h : Computes P env e v p) : Parts P env e v := by
  obtain ⟨t,ht⟩ := h [] ⟨0,0⟩ []
  have he : Explains P (.ret v) [] v := ⟨v,.ret v,.nil v⟩
  obtain ⟨u,hu,hk⟩ := reach_back ht he
  cases hk; cases hu with | eval hp => exact hp

/-- Determinism on exact-valued computations, independent of extra allowance. -/
theorem computes_unique {P env e v w p q} (hv : Computes P env e v p) (hw : Computes P env e w q) : v=w ∧ p=q := by
  obtain ⟨t,ht⟩ := hv [] q []
  obtain ⟨u,hu⟩ := hw [] p []
  let c : Config := ⟨.eval env e,[],p+q,[]⟩
  let a : Outcome := ⟨.returned v,q,t⟩
  let b : Outcome := ⟨.returned w,p,u⟩
  have ha : Ends P none c a := ⟨_,by simpa [c,Pair.add_comm' q p] using ht,rfl⟩
  have hb : Ends P none c b := ⟨_,hu,rfl⟩
  have hab : a=b := (ends_iff.1 ha).symm.trans (ends_iff.1 hb)
  have hx := congrArg Outcome.result hab
  have hp := congrArg Outcome.bal hab
  exact ⟨by simpa [a,b] using hx,by simpa [a,b] using hp.symm⟩

/-- The actual initializer and body, with their exact prices. -/
theorem let_inv {P env s a b v p} (h : Computes P env (.letIn s a b) v p) :
    ∃ u p₁ p₂, Computes P env a u p₁ ∧ Computes P (u::env) b v p₂ ∧ p=p₁+p₂ := by
  cases invert h with
  | letIn ha hb =>
    obtain ⟨p₁,h₁⟩ := ha; obtain ⟨p₂,h₂⟩ := hb
    exact ⟨_,p₁,p₂,h₁,h₂,(computes_unique h (computes_let h₁ h₂)).2⟩
  | operands he _ => simp [Expr.children] at he

/-- The actual subject and exactly the branch selected, or admitted none. -/
theorem analysis_inv {P env s e c arms els v p} (h : Computes P env (.caseOf s e c arms els) v p) :
    ∃ u p₁, Computes P env e u p₁ ∧
      ((∃ env' b p₂, analyse env c arms els u=some (.eval env' b) ∧ Computes P env' b v p₂ ∧ p=p₁+p₂) ∨
       (analyse env c arms els u=some (.ret Value.none) ∧ v=Value.none ∧ p=p₁)) := by
  cases invert h with
  | analysis ha hb =>
    obtain ⟨p₁,h₁⟩ := ha
    cases hb with
    | body hs he =>
      obtain ⟨p₂,h₂⟩ := he
      exact ⟨_,_,h₁,.inl ⟨_,_,_,hs,h₂,(computes_unique h (computes_caseOf h₁ hs h₂)).2⟩⟩
    | outside hs =>
      exact ⟨_,_,h₁,.inr ⟨hs,rfl,(computes_unique h (computes_caseOf_outside h₁ hs)).2⟩⟩
  | operands he _ => simp [Expr.children] at he

/-- For every call, the ordered child values and actual selected callee body. -/
theorem call_inv {P env s f es v p} (h : Computes P env (.call s f es) v p) :
    ∃ vs, Args P env es vs ∧ BodyResult P f vs v := by
  cases invert h with
  | operands he hc =>
    simp [Expr.children] at he
    obtain ⟨rfl,rfl,rfl⟩ := he
    cases hc with | mk ha hq ht =>
      simp [Op.event,Op.priced] at hq
      obtain ⟨rfl,rfl⟩ := hq
      cases ht with | transfer hb => exact ⟨_,ha,hb⟩

/-- For any priced operation, actual ordered child computations and event result. -/
theorem operands_inv {P env e v p s op es} (he : e.children=some (s,op,es)) (h : Computes P env e v p) :
    ∃ vs q c, Args P env es vs ∧ op.event vs=some (q,c) ∧ Tail P c v := by
  cases invert h with
  | loc => simp [Expr.children] at he
  | lit => simp [Expr.children] at he
  | letIn => simp [Expr.children] at he
  | analysis => simp [Expr.children] at he
  | operands he' hc =>
    rw [he] at he'; simp at he'; obtain ⟨rfl,rfl,rfl⟩ := he'
    cases hc with | mk ha hq ht => exact ⟨_,_,_,ha,by simpa using hq,ht⟩

#print axioms invert
#print axioms computes_unique
#print axioms let_inv
#print axioms analysis_inv
#print axioms call_inv
#print axioms operands_inv
end LoomE3.Inverse
