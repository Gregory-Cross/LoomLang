import Init
namespace LayoutAbstract
/-- A mathematical observation, not the E3/E4 wire record. -/
structure Obs where
  site : Nat
  value : Nat
  work : Nat
  cons : Nat
deriving DecidableEq, Repr
structure Written where
  row : Nat
  value : Nat
  work : Nat
  cons : Nat
deriving DecidableEq, Repr
def project (name : Nat→Nat) (x : Written) : Obs :=
  ⟨name x.row,x.value,x.work,x.cons⟩
def observe (name : Nat→Nat) (xs : List Written) := xs.map (project name)
/-- Compositional local relation: each corresponding occurrence projects to
the same abstract observation, in the same order. Record bytes are not inputs. -/
inductive Related (name : Nat→Nat) : List Written → List Obs → Prop
  | nil : Related name [] []
  | step {a b as bs} : project name a=b → Related name as bs →
      Related name (a::as) (b::bs)
theorem same_observations {name xs ys} (h : Related name xs ys) :
    observe name xs=ys := by
  induction h with
  | nil => rfl
  | step e _ ih => simp [observe,e,←ih]
theorem related_append {name as bs cs ds} (h : Related name as bs)
    (g : Related name cs ds) : Related name (as++cs) (bs++ds) := by
  induction h with
  | nil => exact g
  | step e _ ih => exact .step e ih
def bill (xs : List Obs) : Nat×Nat :=
  xs.foldl (fun (p : Nat×Nat) x => (p.1+x.work,p.2+x.cons)) (0,0)
theorem same_bill {name xs ys} (h : Related name xs ys) :
    bill (observe name xs)=bill ys := congrArg bill (same_observations h)
def renamed (f : Nat→Nat) (x : Written) : Written := {x with row := f x.row}
theorem rename_projects (f g name : Nat→Nat) (xs : List Written)
    (h : ∀ a∈xs,g (f a.row)=name a.row) :
    observe g (xs.map (renamed f))=observe name xs := by
  induction xs with
  | nil => rfl
  | cons a as ih =>
    have he : g (f a.row)=name a.row := h a (by simp)
    have ht : ∀ a∈as,g (f a.row)=name a.row := fun a ha=>h a (by simp [ha])
    change project g (renamed f a) :: observe g (as.map (renamed f)) = project name a :: observe name as
    rw [ih ht]
    simp [project,renamed,he]
/-- Pure selected-path model. A false guard does not evaluate/charge a path. -/
def choose (rules : List (Bool×List Obs)) : Option (List Obs) :=
  (rules.find? Prod.fst).map Prod.snd
theorem first_true (body : List Obs) (rest : List (Bool×List Obs)) :
    choose ((true,body)::rest)=some body := rfl
theorem skip_false (body : List Obs) (rest : List (Bool×List Obs)) :
    choose ((false,body)::rest)=choose rest := rfl
theorem all_false (rules : List (Bool×List Obs))
    (h : ∀ r∈rules,r.1=false) : choose rules=none := by
  induction rules with
  | nil => rfl
  | cons a as ih =>
    obtain ⟨b,body⟩:=a
    have hb : b=false := h (b,body) (by simp)
    subst b
    rw [skip_false]
    exact ih (fun r hr=>h r (by simp [hr]))
/-- Repeated abstract occurrence is counted twice: physical row labels do not
change its multiplicity or ordered trace. -/
theorem repeat_twice (o : Obs) (a b:Written) (name:Nat→Nat)
    (ha:project name a=o) (hb:project name b=o) :
    observe name [a,b]=[o,o] := by simp [observe,ha,hb]
theorem duplicate_paid (o : Obs) : bill [o,o]=(o.work+o.work,o.cons+o.cons) := by simp [bill]
#print axioms same_observations
#print axioms related_append
#print axioms same_bill
#print axioms rename_projects
#print axioms first_true
#print axioms skip_false
#print axioms all_false
#print axioms repeat_twice
#print axioms duplicate_paid
end LayoutAbstract
