import Loop
namespace LoomE3.Loop477
open TupleSum

structure SumState where
  done : List Value
  rest : List Value
  acc : Value

def sumEnv (vs : List Value) (a : SumState) : List Value :=
  [.tuple vs, .nat a.done.length, a.acc]

def sumStep (a : SumState) : SumState :=
  match a.rest with
  | [] => a
  | v :: rest => ⟨a.done ++ [v], rest, plus a.acc v⟩

def sumInv (vs : List Value) (n : Nat) (a : SumState) :=
  vs = a.done ++ a.rest ∧ a.rest.length = n

def sumTest (vs : List Value) (a : SumState) := testPrice vs.length a.done.length
def sumArgs (a : SumState) : Pair :=
  read + ((read + lit + (addQuote a.done.length 1).price) +
    (read + (read + read + Quote.price (.known .getInside (2 + bits a.done.length) 0)) +
      (primEvent .add a.acc (a.rest.headD .none)).1.price))

def testExpr : Expr :=
  .prim (at_ "cmp") .compare (.loc (at_ "i1") 1) (.len (at_ "len") (.loc (at_ "t1") 0))

def stepArgs : List Expr :=
  [.loc (at_ "t3") 1,
    .prim (at_ "up") .add (.loc (at_ "i2") 2) (.lit (at_ "one") (.nat 1)),
    .prim (at_ "add") .add (.loc (at_ "s1") 3) (.get (at_ "field") (.loc (at_ "t2") 1) (.loc (at_ "i3") 2))]

theorem test_computes (vs : List Value) (a : SumState) :
    Computes program (sumEnv vs a) testExpr (orderOf a.done.length vs.length) (sumTest vs a) :=
  computes_compare (computes_loc rfl) (computes_len (v := .tuple vs) (computes_loc rfl))

theorem sum_countdown (vs : List Value) (n : Nat) (a : SumState) (ha : sumInv vs n a) :
    Computes program (sumEnv vs a) body
      (finishState sumStep n a).acc
      (countdownPrice sumStep (sumTest vs) sumArgs (fun _ => read) n a) := by
  change Computes program (sumEnv vs a)
    (.caseOf (at_ "test") testExpr order [(0, next)] (some (.loc (at_ "s2") 2))) _ _
  apply countdown_computes (callSite := at_ "rec") (f := 1) (args := stepArgs)
    (I := sumInv vs) (d := ⟨"go",3,.plain body⟩) (result := SumState.acc) (env := sumEnv vs)
  · rfl
  · rfl
  · intro x hx
    have hr : x.rest = [] := List.length_eq_zero_iff.mp hx.2
    have hl : x.done.length = vs.length := by rw [hx.1, hr]; simp
    refine ⟨orderOf x.done.length vs.length, sumEnv vs x, .loc (at_ "s2") 2,
      test_computes vs x, ?_, computes_loc rfl⟩
    simp [orderOf, hl, analyse, findArm, order]
  · intro m x hx
    cases hrest : x.rest with
    | nil => have hh := hx.2; rw [hrest] at hh; simp at hh
    | cons v rest =>
      have hv : vs[x.done.length]? = some v := by rw [hx.1,hrest]; simp
      have hlt : x.done.length < vs.length := by rw [hx.1,hrest,List.length_append,List.length_cons]; omega
      refine ⟨orderOf x.done.length vs.length, .empty :: sumEnv vs x, test_computes vs x, ?_, ?_, ?_⟩
      · simp [orderOf,hlt,analyse,findArm,order,next,stepArgs]
      · unfold sumStep sumArgs
        rw [hrest]
        have hlen : (x.done ++ [v]).length = x.done.length + 1 := by simp
        change Obtains program (.empty :: sumEnv vs x) stepArgs [Value.tuple vs, .nat (x.done ++ [v]).length, plus x.acc v] _
        rw [hlen]
        exact obtains_cons (computes_loc rfl) (obtains_two (computes_add (computes_loc rfl) computes_lit)
          (computes_prim (computes_loc rfl) (computes_get_inside (computes_loc rfl) (computes_loc rfl) hv)))
      · unfold sumInv sumStep
        rw [hrest]
        constructor
        · rw [hx.1,hrest]; simp
        · have hh := hx.2; rw [hrest,List.length_cons] at hh; change rest.length = m; omega
  · exact ha

#print axioms sum_countdown
end LoomE3.Loop477
