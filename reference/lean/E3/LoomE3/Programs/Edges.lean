import LoomE3.Admission
import LoomE3.Programs.Loop
/-
The check of all edges in the shelf's program 09, a certificate for the shortest walk (examples/09-shortest-walk).

    edgesValid(G, n, m, i) = case compare(i, m) of order
        { 0 => case edgeValid(get(G, i), n) of truth { 0 => false ; 1 => edgesValid(G, n, m, add(i, 1)) } ; 1 => true ; 2 => false }

It is a loop by a call in last place that may end early. What its helpers return and cost is proved here too, not assumed.
The seven definitions are those of the shelf, sites included; checks/Audit.lean reads the shelf's document and compares.
SOURCE examples/09-shortest-walk/program.json: ""s005":["call","edgeValid",["s006","s009"]]"
Outside: the rest of program 09, and lists with an entry that is no edge in the sense of `Edge` below.
-/
namespace LoomE3.Edges

/-- An answer of the choice `truth`: `truth.1` for yes, `truth.0` for no. -/
def bool (b : Bool) : Value := .case truth b.toNat .empty
def no : Value := .case truth 0 .empty
def yes : Value := .case truth 1 .empty

/-- The positions of the seven definitions in a program. -/
structure Ix where
  eq : Nat
  le : Nat
  natok : Nat
  vertex : Nat
  signed : Nat
  edgeValid : Nat
  edgesValid : Nat

/-- Where they stand in program 09. -/
def shelf : Ix := ⟨8, 13, 17, 23, 22, 4, 7⟩

/-! ## The definitions -/

def eq' (o : String) : Site := ⟨"eq", o⟩
def le' (o : String) : Site := ⟨"le", o⟩
def nat' (o : String) : Site := ⟨"natok", o⟩
def vtx' (o : String) : Site := ⟨"vertex", o⟩
def sgn' (o : String) : Site := ⟨"signed", o⟩
def edge' (o : String) : Site := ⟨"edgeValid", o⟩
def all' (o : String) : Site := ⟨"edgesValid", o⟩

/-- a = b -/
def eqBody : Expr :=
  .caseOf (eq' "s000") (.prim (eq' "s001") .compare (.loc (eq' "s002") 0) (.loc (eq' "s003") 1)) order
    [(0, .lit (eq' "s004") no),
     (1, .lit (eq' "s005") yes),
     (2, .lit (eq' "s006") no)] none

/-- a ≤ b -/
def leBody : Expr :=
  .caseOf (le' "s000") (.prim (le' "s001") .compare (.loc (le' "s002") 0) (.loc (le' "s003") 1)) order
    [(0, .lit (le' "s004") yes),
     (1, .lit (le' "s005") yes),
     (2, .lit (le' "s006") no)] none

/-- Is a a natural? The comparison with 0 decides it. -/
def natokBody (ix : Ix) : Expr :=
  .call (nat' "s000") ix.le [.lit (nat' "s001") (.nat 0), .loc (nat' "s002") 0]

/-- 1 ≤ x and x ≤ n -/
def vertexBody (ix : Ix) : Expr :=
  .caseOf (vtx' "s000") (.call (vtx' "s001") ix.le [.lit (vtx' "s002") (.nat 1), .loc (vtx' "s003") 0]) truth
    [(0, .lit (vtx' "s004") no),
     (1, .caseOf (vtx' "s005") (.call (vtx' "s006") ix.le [.loc (vtx' "s007") 1, .loc (vtx' "s008") 2]) truth
      [(0, .lit (vtx' "s009") no),
       (1, .lit (vtx' "s010") yes)] none)] none

/-- A pair of naturals of which one is 0. -/
def signedBody (ix : Ix) : Expr :=
  .caseOf (sgn' "s000") (.call (sgn' "s001") ix.eq [.len (sgn' "s002") (.loc (sgn' "s003") 0), .lit (sgn' "s004") (.nat 2)]) truth
    [(0, .lit (sgn' "s005") no),
     (1, .letIn (sgn' "s006") (.get (sgn' "s007") (.loc (sgn' "s008") 1) (.lit (sgn' "s009") (.nat 0)))
    (.letIn (sgn' "s010") (.get (sgn' "s011") (.loc (sgn' "s012") 2) (.lit (sgn' "s013") (.nat 1)))
    (.caseOf (sgn' "s014") (.call (sgn' "s015") ix.natok [.loc (sgn' "s016") 1]) truth
      [(0, .lit (sgn' "s017") no),
       (1, .caseOf (sgn' "s018") (.call (sgn' "s019") ix.natok [.loc (sgn' "s020") 1]) truth
        [(0, .lit (sgn' "s021") no),
         (1, .caseOf (sgn' "s022") (.call (sgn' "s023") ix.eq [.loc (sgn' "s024") 3, .lit (sgn' "s025") (.nat 0)]) truth
          [(0, .call (sgn' "s026") ix.eq [.loc (sgn' "s027") 3, .lit (sgn' "s028") (.nat 0)]),
           (1, .lit (sgn' "s029") yes)] none)] none)] none)))] none

/-- Three fields: two points and a cost. -/
def edgeValidBody (ix : Ix) : Expr :=
  .caseOf (edge' "s000") (.call (edge' "s001") ix.eq [.len (edge' "s002") (.loc (edge' "s003") 0), .lit (edge' "s004") (.nat 3)]) truth
    [(0, .lit (edge' "s005") no),
     (1, .caseOf (edge' "s006") (.call (edge' "s007") ix.vertex
      [.get (edge' "s008") (.loc (edge' "s009") 1) (.lit (edge' "s010") (.nat 0)),
       .loc (edge' "s011") 2]) truth
      [(0, .lit (edge' "s012") no),
       (1, .caseOf (edge' "s013") (.call (edge' "s014") ix.vertex
        [.get (edge' "s015") (.loc (edge' "s016") 2) (.lit (edge' "s017") (.nat 1)),
         .loc (edge' "s018") 3]) truth
        [(0, .lit (edge' "s019") no),
         (1, .caseOf (edge' "s020") (.call (edge' "s021") ix.signed
          [.get (edge' "s022") (.loc (edge' "s023") 3) (.lit (edge' "s024") (.nat 2))]) truth
          [(0, .lit (edge' "s025") no),
           (1, .lit (edge' "s026") yes)] none)] none)] none)] none

/-- The loop. Its variables are G, n, m, i. -/
def edgesValidBody (ix : Ix) : Expr :=
  .caseOf (all' "s000") (.prim (all' "s001") .compare (.loc (all' "s002") 3) (.loc (all' "s003") 2)) order
    [(0, .caseOf (all' "s004") (.call (all' "s005") ix.edgeValid
      [.get (all' "s006") (.loc (all' "s007") 1) (.loc (all' "s008") 4),
       .loc (all' "s009") 2]) truth
      [(0, .lit (all' "s010") no),
       (1, .call (all' "s011") ix.edgesValid
        [.loc (all' "s012") 2,
         .loc (all' "s013") 3,
         .loc (all' "s014") 4,
         .prim (all' "s015") .add (.loc (all' "s016") 5) (.lit (all' "s017") (.nat 1))])] none),
     (1, .lit (all' "s018") yes),
     (2, .lit (all' "s019") no)] none

/-- The seven definitions with their names and numbers of parameters. -/
def defs (ix : Ix) : List (Nat × Def) :=
  [(ix.eq, ⟨"eq", 2, .plain eqBody⟩), (ix.le, ⟨"le", 2, .plain leBody⟩), (ix.natok, ⟨"natok", 1, .plain (natokBody ix)⟩),
   (ix.vertex, ⟨"vertex", 2, .plain (vertexBody ix)⟩), (ix.signed, ⟨"signed", 1, .plain (signedBody ix)⟩),
   (ix.edgeValid, ⟨"edgeValid", 2, .plain (edgeValidBody ix)⟩), (ix.edgesValid, ⟨"edgesValid", 4, .plain (edgesValidBody ix)⟩)]

/-- P has them at these positions. What else P has doesn't matter. -/
def Has (P : Program) (ix : Ix) : Prop := ∀ q ∈ defs ix, P.defs[q.1]? = some q.2

section
variable {P : Program} {ix : Ix} (h : Has P ix)
include h
theorem Has.eq : P.defs[ix.eq]? = some ⟨"eq", 2, .plain eqBody⟩ := h (ix.eq, _) (by simp [defs])
theorem Has.le : P.defs[ix.le]? = some ⟨"le", 2, .plain leBody⟩ := h (ix.le, _) (by simp [defs])
theorem Has.natok : P.defs[ix.natok]? = some ⟨"natok", 1, .plain (natokBody ix)⟩ := h (ix.natok, _) (by simp [defs])
theorem Has.vertex : P.defs[ix.vertex]? = some ⟨"vertex", 2, .plain (vertexBody ix)⟩ := h (ix.vertex, _) (by simp [defs])
theorem Has.signed : P.defs[ix.signed]? = some ⟨"signed", 1, .plain (signedBody ix)⟩ := h (ix.signed, _) (by simp [defs])
theorem Has.edgeValid : P.defs[ix.edgeValid]? = some ⟨"edgeValid", 2, .plain (edgeValidBody ix)⟩ :=
  h (ix.edgeValid, _) (by simp [defs])
theorem Has.edgesValid : P.defs[ix.edgesValid]? = some ⟨"edgesValid", 4, .plain (edgesValidBody ix)⟩ :=
  h (ix.edgesValid, _) (by simp [defs])
end

/-! ## Prices, and what an edge should be -/

def read : Pair := localQuote.price
def lit : Pair := literalQuote.price
def call : Pair := callQuote.price
/-- Price of `get` inside a tuple at position i, and of `length` of a tuple with m fields. -/
def getAt (i : Nat) : Pair := Quote.price (.known .getInside (2 + bits i) 0)
def lenOf (m : Nat) : Pair := Quote.price (.known .lengthTuple (1 + bits m) (bits m))

/-- `eq` and `le` on x, y cost the same. -/
def cmpPrice (x y : Nat) : Pair := read + read + (compareQuote x y).price + lit
def natokPrice (x : Nat) : Pair := lit + read + call + cmpPrice 0 x
def isVertex (n x : Nat) : Bool := decide (1 ≤ x) && decide (x ≤ n)
def vertexPrice (n x : Nat) : Pair :=
  lit + read + call + cmpPrice 1 x + bif decide (1 ≤ x) then read + read + call + cmpPrice x n + lit else lit
/-- The cost a − b, written as the pair ⟨a,b⟩. -/
def signedPrice (a b : Nat) : Pair :=
  read + lenOf 2 + lit + call + cmpPrice 2 2 + (read + lit + getAt 0 + (read + lit + getAt 1 + (read + call + natokPrice a +
    (read + call + natokPrice b + (read + lit + call + cmpPrice a 0 + bif a == 0 then lit else read + lit + call + cmpPrice b 0)))))

/-- An edge as the shelf writes it, ⟨u, v, ⟨a, b⟩⟩: from u to v at the cost a − b. Any naturals, right or wrong. -/
structure Edge where
  u : Nat
  v : Nat
  a : Nat
  b : Nat
def Edge.value (e : Edge) : Value := .tuple [.nat e.u, .nat e.v, .tuple [.nat e.a, .nat e.b]]

/-- Both ends are among the points 1, …, n, and one of the two parts of the cost is 0. -/
def Edge.good (n : Nat) (e : Edge) : Bool := isVertex n e.u && (isVertex n e.v && (e.a == 0 || e.b == 0))

theorem Edge.good_iff {n : Nat} {e : Edge} :
    e.good n = true ↔ (1 ≤ e.u ∧ e.u ≤ n) ∧ (1 ≤ e.v ∧ e.v ≤ n) ∧ (e.a = 0 ∨ e.b = 0) := by
  simp [Edge.good, isVertex]

/-- Price of `edgeValid`. It stops at the first of the three questions that is answered by no. -/
def edgePrice (n : Nat) (e : Edge) : Pair :=
  read + lenOf 3 + lit + call + cmpPrice 3 3 + (read + lit + getAt 0 + read + call + vertexPrice n e.u +
    bif isVertex n e.u then read + lit + getAt 1 + read + call + vertexPrice n e.v +
      bif isVertex n e.v then read + lit + getAt 2 + call + signedPrice e.a e.b + lit else lit
    else lit)

/-! ## The helpers -/

/-- A question, and if its answer is yes a second one. -/
theorem computes_both {P env s e s₀ e₁ c d p q} (h : Computes P env e (bool c) p)
    (h₁ : c = true → Computes P (.empty :: env) e₁ (bool d) q) :
    Computes P env (.caseOf s e truth [(0, .lit s₀ no), (1, e₁)] none) (bool (c && d)) (p + bif c then q else lit) := by
  cases c with
  | false => exact computes_caseOf h rfl computes_lit
  | true => exact computes_caseOf h rfl (h₁ rfl)

/-- The last question. -/
theorem computes_last {P env s e s₀ s₁ c p} (h : Computes P env e (bool c) p) :
    Computes P env (.caseOf s e truth [(0, .lit s₀ no), (1, .lit s₁ yes)] none) (bool c) (p + lit) := by
  cases c <;> exact computes_caseOf h rfl computes_lit

theorem computes_len_tuple {P env s e vs p} (h : Computes P env e (.tuple vs) p) :
    Computes P env (.len s e) (.nat vs.length) (p + lenOf vs.length) := computes_len h

theorem eq_computes {P} (x y : Nat) : Computes P [.nat x, .nat y] eqBody (bool (x == y)) (cmpPrice x y) := by
  have h : Computes P [.nat x, .nat y] _ _ _ := computes_compare (s := eq' "s001") (x := x) (y := y)
    (l := .loc (eq' "s002") 0) (r := .loc (eq' "s003") 1)
    (computes_loc rfl) (computes_loc rfl)
  rcases Nat.lt_trichotomy x y with hx | rfl | hx
  · rw [orderOf_lt hx] at h
    rw [show (x == y) = false by simp; omega]; exact computes_caseOf h rfl computes_lit
  · rw [orderOf_eq] at h
    rw [show (x == x) = true by simp]; exact computes_caseOf h rfl computes_lit
  · rw [orderOf_gt hx] at h
    rw [show (x == y) = false by simp; omega]; exact computes_caseOf h rfl computes_lit

theorem le_computes {P} (x y : Nat) : Computes P [.nat x, .nat y] leBody (bool (decide (x ≤ y))) (cmpPrice x y) := by
  have h : Computes P [.nat x, .nat y] _ _ _ := computes_compare (s := le' "s001") (x := x) (y := y)
    (l := .loc (le' "s002") 0) (r := .loc (le' "s003") 1)
    (computes_loc rfl) (computes_loc rfl)
  rcases Nat.lt_trichotomy x y with hx | rfl | hx
  · rw [orderOf_lt hx] at h
    rw [show decide (x ≤ y) = true by simp; omega]; exact computes_caseOf h rfl computes_lit
  · rw [orderOf_eq] at h
    rw [show decide (x ≤ x) = true by simp]; exact computes_caseOf h rfl computes_lit
  · rw [orderOf_gt hx] at h
    rw [show decide (x ≤ y) = false by simp; omega]; exact computes_caseOf h rfl computes_lit

section
variable {P : Program} {ix : Ix} (h : Has P ix)
include h

theorem natok_computes (x : Nat) : Computes P [.nat x] (natokBody ix) (bool true) (natokPrice x) := by
  have := le_computes (P := P) 0 x
  rw [show decide (0 ≤ x) = true by simp] at this
  exact computes_call (obtains_two computes_lit (computes_loc rfl)) h.le rfl this

theorem vertex_computes (n x : Nat) : Computes P [.nat x, .nat n] (vertexBody ix) (bool (isVertex n x)) (vertexPrice n x) :=
  computes_both (computes_call (obtains_two computes_lit (computes_loc rfl)) h.le rfl (le_computes 1 x)) fun _ =>
    computes_last (computes_call (obtains_two (computes_loc rfl) (computes_loc rfl)) h.le rfl (le_computes x n))

theorem signed_computes (a b : Nat) :
    Computes P [.tuple [.nat a, .nat b]] (signedBody ix) (bool (a == 0 || b == 0)) (signedPrice a b) := by
  refine computes_both (c := true) (d := a == 0 || b == 0) (computes_call (obtains_two
    (computes_len_tuple (vs := [.nat a, .nat b]) (computes_loc rfl)) computes_lit) h.eq rfl (eq_computes 2 2)) fun _ => ?_
  refine computes_let (computes_get_inside (computes_loc rfl) computes_lit rfl) ?_
  refine computes_let (computes_get_inside (computes_loc rfl) computes_lit rfl) ?_
  refine computes_both (c := true) (d := a == 0 || b == 0)
    (computes_call (obtains_one (computes_loc rfl)) h.natok rfl (natok_computes h a)) fun _ => ?_
  refine computes_both (c := true) (d := a == 0 || b == 0)
    (computes_call (obtains_one (computes_loc rfl)) h.natok rfl (natok_computes h b)) fun _ => ?_
  have hq := computes_call (s := sgn' "s023") (obtains_two (computes_loc (P := P) (s := sgn' "s024") (i := 3)
    (env := [.empty, .empty, .nat b, .nat a, .empty, .tuple [.nat a, .nat b]]) rfl)
    (computes_lit (s := sgn' "s025"))) h.eq rfl (eq_computes a 0)
  cases ha : a == 0 with
  | true => rw [ha] at hq; exact computes_caseOf hq rfl computes_lit
  | false =>
    rw [ha] at hq
    exact computes_caseOf hq rfl (computes_call (obtains_two (computes_loc rfl) computes_lit) h.eq rfl (eq_computes b 0))

/-- `edgeValid` says whether the edge is good, at the price `edgePrice`. -/
theorem edgeValid_computes (n : Nat) (e : Edge) :
    Computes P [e.value, .nat n] (edgeValidBody ix) (bool (e.good n)) (edgePrice n e) :=
  computes_both (c := true) (computes_call (obtains_two (computes_len_tuple
    (vs := [.nat e.u, .nat e.v, .tuple [.nat e.a, .nat e.b]]) (computes_loc rfl)) computes_lit) h.eq rfl (eq_computes 3 3)) fun _ =>
    computes_both (computes_call (obtains_two (computes_get_inside (computes_loc rfl) computes_lit rfl) (computes_loc rfl))
      h.vertex rfl (vertex_computes h n e.u)) fun _ =>
      computes_both (computes_call (obtains_two (computes_get_inside (computes_loc rfl) computes_lit rfl) (computes_loc rfl))
        h.vertex rfl (vertex_computes h n e.v)) fun _ =>
        computes_last (computes_call (obtains_one (computes_get_inside (computes_loc rfl) computes_lit rfl))
          h.signed rfl (signed_computes h e.a e.b))

end

/-! ## The loop -/

/-- The position of the first edge that isn't good, or the length if all are. This many turns lead into a next one. -/
def firstBad (n : Nat) (es : List Edge) : Nat := es.findIdx fun e => !e.good n

/-- What turn j finds. -/
def env (n : Nat) (es : List Edge) (j : Nat) : List Value := [.tuple (es.map Edge.value), .nat n, .nat es.length, .nat j]

def testPrice (es : List Edge) (j : Nat) : Pair := read + read + (compareQuote j es.length).price
def checkPrice (n : Nat) (es : List Edge) (j : Nat) : Pair :=
  read + read + getAt j + read + call + (es[j]?.map (edgePrice n)).getD ⟨0, 0⟩
/-- Price of a turn that finds a good edge. -/
def cost (n : Nat) (es : List Edge) (j : Nat) : Pair :=
  testPrice es j + checkPrice n es j + (read + (read + (read + (read + lit + (addQuote j 1).price))) + call)
/-- Price of the last turn, which finds no edge or one that isn't good. -/
def lastPrice (n : Nat) (es : List Edge) : Pair :=
  testPrice es (firstBad n es) + if firstBad n es < es.length then checkPrice n es (firstBad n es) + lit else lit

/-- The exact price of `edgesValid` from the first edge on. -/
def loopPrice (n : Nat) (es : List Edge) : Pair := upTo (cost n es) (firstBad n es) + lastPrice n es

section
variable {P : Program} {ix : Ix} (h : Has P ix)
include h

omit h in
theorem test_computes (n : Nat) (es : List Edge) (j : Nat) : Computes P (env n es j)
    (.prim (all' "s001") .compare (.loc (all' "s002") 3) (.loc (all' "s003") 2)) (orderOf j es.length) (testPrice es j) :=
  computes_compare (computes_loc rfl) (computes_loc rfl)

theorem check_computes (n : Nat) (es : List Edge) (j : Nat) (hj : j < es.length) :
    Computes P (.empty :: env n es j) (.call (all' "s005") ix.edgeValid
      [.get (all' "s006") (.loc (all' "s007") 1) (.loc (all' "s008") 4), .loc (all' "s009") 2])
      (bool (es[j].good n)) (checkPrice n es j) := by
  rw [checkPrice, List.getElem?_eq_getElem hj]
  exact computes_call (obtains_two (computes_get_inside (computes_loc rfl) (computes_loc rfl)
    (by rw [List.getElem?_map, List.getElem?_eq_getElem hj]; rfl)) (computes_loc rfl)) h.edgeValid rfl
    (edgeValid_computes h n es[j])

theorem turn (n : Nat) (es : List Edge) (j : Nat) (hj : j < firstBad n es) :
    Passes P (env n es j) (edgesValidBody ix) (env n es (j + 1)) (edgesValidBody ix) (cost n es j) := by
  have hl : j < es.length := Nat.lt_of_lt_of_le hj List.findIdx_le_length
  have hg : es[j].good n = true := by simpa using List.not_of_lt_findIdx hj
  have ht := test_computes (P := P) n es j
  have hc := check_computes h n es j hl
  rw [orderOf_lt hl] at ht
  rw [hg] at hc
  exact ((passes_caseOf ht rfl).trans (passes_caseOf hc rfl)).trans (passes_call (obtains_cons (computes_loc rfl)
    (obtains_cons (computes_loc rfl) (obtains_two (computes_loc rfl) (computes_add (computes_loc rfl) computes_lit))))
    h.edgesValid rfl)

theorem last (n : Nat) (es : List Edge) : Computes P (env n es (firstBad n es)) (edgesValidBody ix)
    (bool (es.all (Edge.good n))) (lastPrice n es) := by
  have ht := test_computes (P := P) n es (firstBad n es)
  rw [lastPrice]
  split
  · rename_i hl
    have hb : es[firstBad n es].good n = false := by
      simpa using (show (!es[firstBad n es].good n) = true from List.findIdx_getElem (w := hl))
    have hc := check_computes h n es _ hl
    rw [orderOf_lt hl] at ht
    rw [hb] at hc
    rw [show es.all (Edge.good n) = false from List.all_eq_false.2 ⟨_, List.getElem_mem hl, by simp [hb]⟩]
    exact computes_caseOf ht rfl (computes_caseOf hc rfl computes_lit)
  · rename_i hl
    have he : firstBad n es = es.length := Nat.le_antisymm List.findIdx_le_length (Nat.le_of_not_lt hl)
    rw [show es.all (Edge.good n) = true from List.all_eq_true.2 fun e he' => by simpa using List.findIdx_eq_length.1 he e he']
    rw [he, orderOf_eq] at ht
    rw [he]
    exact computes_caseOf ht rfl computes_lit

/-- THE CHECK OF ALL EDGES. In every program that has the seven definitions, on every number n and every list of edges, the
empty one included: `edgesValid` says whether all of them are good, at the price `loopPrice`. -/
theorem edgesValid_computes (n : Nat) (es : List Edge) :
    Computes P (env n es 0) (edgesValidBody ix) (bool (es.all (Edge.good n))) (loopPrice n es) :=
  loop (turn h n es) (last h n es)

/-- An allowance given at the start of the body of `edgesValid`, that pays for the first j edges, all good, and not for the whole
turn of the next good one, is refused in that turn. -/
theorem refused_at_edge (n : Nat) (es : List Edge) {j : Nat} {a : Pair} (hj : j < firstBad n es) (h₁ : upTo (cost n es) j ≤ a)
    (h₂ : ¬ upTo (cost n es) (j + 1) ≤ a) (k : List Frame) (t : List Event) :
    ∃ t' b o r q, a = upTo (cost n es) j + b ∧
      Reach P none ⟨.eval (env n es 0) (edgesValidBody ix), k, a, t⟩ ⟨.eval (env n es j) (edgesValidBody ix), k, b, t'⟩ ∧
      Ends P none ⟨.eval (env n es j) (edgesValidBody ix), k, b, t'⟩ o ∧ o.result = .cut r ∧
      total o.trace = total t + upTo (cost n es) j + q ∧ q ≤ cost n es j ∧ ¬ cost n es j ≤ q :=
  loop_cut (turn h n es) hj h₁ h₂ k t

/-- One given there too, that pays for all good edges before the first bad one, or before the end, and not for what comes then,
is refused there. Of a whole program around the loop neither theorem says where it is refused. -/
theorem refused_at_last (n : Nat) (es : List Edge) {a : Pair} (h₁ : upTo (cost n es) (firstBad n es) ≤ a)
    (h₂ : ¬ loopPrice n es ≤ a) (k : List Frame) (t : List Event) :
    ∃ t' b o r q, a = upTo (cost n es) (firstBad n es) + b ∧
      Reach P none ⟨.eval (env n es 0) (edgesValidBody ix), k, a, t⟩
        ⟨.eval (env n es (firstBad n es)) (edgesValidBody ix), k, b, t'⟩ ∧
      Ends P none ⟨.eval (env n es (firstBad n es)) (edgesValidBody ix), k, b, t'⟩ o ∧ o.result = .cut r ∧
      total o.trace = total t + upTo (cost n es) (firstBad n es) + q ∧ q ≤ lastPrice n es ∧ ¬ lastPrice n es ≤ q :=
  loop_cut_last (turn h n es) (last h n es) h₁ h₂ k t

end

/-! ## A whole program around it -/

def ask (o : String) : Site := ⟨"edges", o⟩
/-- `edges(q) = edgesValid(get(q, 1), get(q, 0), length(get(q, 1)), 0)`, on ⟨n, G⟩. -/
def entry : Expr :=
  .call (ask "call") 7 [.get (ask "G") (.loc (ask "q1") 0) (.lit (ask "i1") (.nat 1)),
    .get (ask "n") (.loc (ask "q2") 0) (.lit (ask "i2") (.nat 0)),
    .len (ask "m") (.get (ask "H") (.loc (ask "q3") 0) (.lit (ask "i3") (.nat 1))), .lit (ask "i") (.nat 0)]

def small : Ix := ⟨1, 2, 3, 4, 5, 6, 7⟩
def program : Program := ⟨[], ⟨"edges", 1, .plain entry⟩ :: (defs small).map (·.2), 0⟩

theorem program_has : Has program small := by
  intro q hq
  simp only [defs, List.mem_cons, List.not_mem_nil, or_false] at hq
  rcases hq with rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> rfl

theorem admitted : program.admitted = true := by decide

def fullPrice (n : Nat) (es : List Edge) : Pair :=
  entryQuote.price + (read + lit + getAt 1 + (read + lit + getAt 0 + (read + lit + getAt 1 + lenOf es.length + lit)) + call +
    loopPrice n es)

theorem correct (n : Nat) (es : List Edge) :
    Returns program (.tuple [.nat n, .tuple (es.map Edge.value)]) (bool (es.all (Edge.good n))) (fullPrice n es) := by
  refine program_returns_whole rfl rfl (computes_call (obtains_cons (computes_get_inside (computes_loc rfl) computes_lit rfl)
    (obtains_cons (computes_get_inside (computes_loc rfl) computes_lit rfl) (obtains_two ?_ computes_lit))) rfl rfl
    (edgesValid_computes program_has n es))
  have := computes_len_tuple (P := program) (s := ask "m") (computes_get_inside (s := ask "H") (computes_loc (s := ask "q3") (i := 0)
    (env := [.tuple [.nat n, .tuple (es.map Edge.value)]]) rfl) (computes_lit (s := ask "i3") (v := .nat 1)) rfl)
  rwa [List.length_map] at this

theorem enters (n : Nat) (es : List Edge) : program.enters none (.tuple [.nat n, .tuple (es.map Edge.value)]) = true := by
  have hx : (Value.tuple (es.map Edge.value)).ok program = true := by
    rw [Value.ok, Value.allOk_iff]
    intro v hv
    obtain ⟨e, _, rfl⟩ := List.mem_map.1 hv
    rfl
  simp only [Program.enters, Bool.and_eq_true]
  exact ⟨⟨⟨admitted, by simp only [Value.ok, Value.allOk] at hx ⊢; simp [hx]⟩, by decide⟩, rfl⟩

/-- The claim about every n and every list of edges, with what happens below the price and with the checks before entry. -/
theorem solves : Solves program (fun q : Nat × List Edge => .tuple [.nat q.1, .tuple (q.2.map Edge.value)])
    (fun q => bool (q.2.all (Edge.good q.1))) (fun q => fullPrice q.1 q.2) :=
  ⟨⟨(0, [])⟩, fun q => ⟨enters q.1 q.2, correct q.1 q.2⟩⟩

end LoomE3.Edges
