# Exact Lean theorem headers (no proofs)

~~~lean
theorem column_exact (x d c : Bool) :
    bit (column x d c).1 + 2 * bit (column x d c).2 = bit x + bit d + bit c
~~~

~~~lean
theorem bit_bound (x : Bool) : bit x ≤ 1
~~~

~~~lean
theorem value_bound (xs : List Bool) : value xs < 2 ^ xs.length
~~~

~~~lean
theorem adjusted_value (ds : List Bool) :
    value (adjusted true ds) + value ds + 1 = 2 ^ ds.length
~~~

~~~lean
theorem adjusted_false (ds : List Bool) : adjusted false ds = ds
~~~

~~~lean
theorem sweep_length (s : Bool) (olds ds : List Bool) (p c l : Bool)
    (h : olds.length = ds.length) :
    (sweep s olds ds p c l).digits.length = olds.length ∧
    (sweep s olds ds p c l).actions = olds.length
~~~

~~~lean
theorem sweep_exact (s : Bool) (olds ds : List Bool) (p c l : Bool)
    (h : olds.length = ds.length) :
    value (sweep s olds ds p c l).digits +
      2 ^ olds.length * (bit (sweep s olds ds p c l).carry + bit (sweep s olds ds p c l).oldTop)
    = 2 * value olds + bit p + value (adjusted s ds) + bit c
~~~

~~~lean
theorem sweep_sign (s : Bool) (olds ds : List Bool) (p c l : Bool)
  (h : olds.length = ds.length) :
  (sweep s olds ds p c l).sign = lastBit (sweep s olds ds p c l).digits l
~~~

~~~lean
theorem lastBit_bound (xs : List Bool) (l : Bool) (h : xs ≠ []) :
  (lastBit xs l = true ↔ 2 ^ (xs.length - 1) ≤ value xs)
~~~

~~~lean
theorem value_append (xs ys : List Bool) : value (xs ++ ys) = value xs + 2 ^ xs.length * value ys
~~~

~~~lean
theorem padded_value (ds : List Bool) : value (ds ++ [false]) = value ds
~~~

~~~lean
theorem sign_range (xs : List Bool) (b : Nat) (sgn : Bool)
    (hlen : xs.length = b+1) (hs : sgn = lastBit xs false) :
    -((2^b : Nat) : Int) ≤ signed xs sgn ∧ signed xs sgn < ((2^b : Nat) : Int) ∧
    (sgn = true ↔ signed xs sgn < 0)
~~~

~~~lean
theorem round_exact (ds old : List Bool) (sgn x : Bool)
    (hlen : old.length = ds.length+1) (hs : sgn = lastBit old false)
    (lo : -(value ds : Int) ≤ signed old sgn) (hi : signed old sgn < value ds) :
    let r := round ds old sgn x
    r.digits.length = ds.length+1 ∧ r.actions = ds.length+1 ∧
    r.sign = lastBit r.digits false ∧
    signed r.digits r.sign =
      2 * signed old sgn + bit x + (if sgn then (value ds : Int) else -(value ds : Int)) ∧
    -(value ds : Int) ≤ signed r.digits r.sign ∧ signed r.digits r.sign < value ds
~~~

~~~lean
theorem correction_count (neg : Bool) (old ds : List Bool) (c : Bool)
    (h : ds.length ≤ old.length) :
    (correct neg old ds c).digits.length = ds.length ∧
    (correct neg old ds c).actions = ds.length
~~~

~~~lean
theorem correction_exact (neg : Bool) (old ds : List Bool) (c : Bool)
    (h : ds.length ≤ old.length) :
    value (correct neg old ds c).digits +
      2 ^ ds.length * bit (correct neg old ds c).carry =
      value (old.take ds.length) + (if neg then value ds else 0) + bit c
~~~

~~~lean
theorem low_top (old : List Bool) (b : Nat) (sgn : Bool)
   (h : old.length = b+1) (hs : sgn = lastBit old false) :
    value old = value (old.take b) + 2 ^ b * bit sgn
~~~

~~~lean
theorem correction_final (old ds : List Bool) (sgn : Bool)
    (h : old.length = ds.length + 1) (hs : sgn = lastBit old false)
    (lo : -(value ds : Int) ≤ signed old sgn) (hi : signed old sgn < value ds) :
    let r := correct sgn old ds false
    r.digits.length = ds.length ∧ r.actions = ds.length ∧
      (value r.digits : Int) = signed old sgn + (if sgn then (value ds : Int) else 0) ∧
      value r.digits < value ds
~~~

~~~lean
theorem step_identity (ds old q : List Bool) (sgn x : Bool)
    (hlen : old.length = ds.length+1) (hs : sgn = lastBit old false)
    (lo : -(value ds : Int) ≤ signed old sgn) (hi : signed old sgn < value ds) :
    let s := round ds old sgn x
    (value ds : Int) * value ((!s.sign)::q) + residue ds s.digits s.sign =
    2*((value ds : Int) * value q + residue ds old sgn) + bit x
~~~

~~~lean
theorem rounds_proof (ds xs old q : List Bool) (sgn : Bool)
    (hlen : old.length = ds.length+1) (hs : sgn = lastBit old false)
    (lo : -(value ds : Int) ≤ signed old sgn) (hi : signed old sgn < value ds) :
    let out := rounds ds xs old sgn q
    (value ds : Int) * value out.q + value out.r =
      foldDigits ((value ds : Int) * value q + residue ds old sgn) xs ∧
    value out.r < value ds ∧ out.q.length = q.length + xs.length ∧
    out.r.length = ds.length ∧ out.actions = xs.length*(ds.length+2)+ds.length
~~~

~~~lean
theorem load_eq (xs buf : List Bool) : load xs buf = xs.reverse ++ buf
~~~

~~~lean
theorem fold_value (xs : List Bool) (v : Int) :
  foldDigits v xs = (2 ^ xs.length : Nat) * v + value xs.reverse
~~~

~~~lean
theorem input_prefix (pre suffix : List Bool) :
  foldDigits (value pre.reverse : Int) suffix = value ((pre++suffix).reverse)
~~~

~~~lean
theorem load_sign (pre : List Bool) : lastBit (load pre [false,false]) false = false
~~~

~~~lean
theorem onePass_correct (pre suffix ds : List Bool)
    (hp : pre.length+1 = ds.length) (hd : lastBit ds false = true)
    (hne : ds ≠ []) :
    let o := onePass pre suffix ds
    value ((pre++suffix).reverse) = value ds * value o.q + value o.r ∧
    value o.r < value ds ∧ o.q.length = suffix.length ∧ o.r.length = ds.length ∧
    o.actions = (ds.length+1)+suffix.length*(ds.length+2)+ds.length
~~~

~~~lean
theorem divide_correct (n ds : List Bool)
    (hwidth : ds.length ≤ n.length) (hd : lastBit ds false = true) (hne : ds ≠ []) :
    let o := divide n ds
    let K := n.length-ds.length+1
    let B := ds.length+1
    value n.reverse = value ds * value o.q + value o.r ∧ value o.r < value ds ∧
    o.q.length = K ∧ o.r.length = ds.length ∧ o.actions = B+K*(B+1)+ds.length
~~~

~~~lean
theorem sig_bound (xs : List Bool) : sigWidth xs ≤ xs.length
~~~

~~~lean
theorem sig_value (xs : List Bool) :
    value xs < 2 ^ sigWidth xs ∧ (sigWidth xs>0 → 2^(sigWidth xs-1) ≤ value xs)
~~~

~~~lean
theorem canonical_bounds (xs : List Bool) (h : xs ≠ []) :
    1 ≤ canonWidth xs ∧ canonWidth xs ≤ xs.length ∧ value xs < 2 ^ canonWidth xs ∧
    (value xs > 0 → 2^(canonWidth xs-1) ≤ value xs)
~~~

~~~lean
theorem emitSlots_exact (xs : List Bool) (w : Nat) :
    (emitSlots xs w).1 = xs.take w ∧ (emitSlots xs w).2 = xs.length
~~~

~~~lean
theorem trim_value (xs : List Bool) (w : Nat) (h : sigWidth xs ≤ w) :
    value (xs.take w) = value xs
~~~

~~~lean
theorem formula_difference (a b : Nat) : dotCReserve a b = cloudReserve a b + 2
~~~

~~~lean
theorem twoPass_count (n ds : List Bool)
    (h : ds.length ≤ n.length) (hd : lastBit ds false = true) (hne : ds ≠ []) :
    twoPassActions n ds = cloudReserve n.length ds.length
~~~

~~~lean
theorem retained_correct (n ds : List Bool)
    (h : ds.length ≤ n.length) (hd : lastBit ds false = true) (hne : ds ≠ []) :
    let out := retained n ds
    let dry := divide n ds
    let K := n.length-ds.length+1
    let B := ds.length+1
    let R := n.length+4
    value out.q = value dry.q ∧ value out.r = value dry.r ∧
    dry.q.length = K ∧ dry.r.length = ds.length ∧
    out.q.length + out.r.length + 3 ≤ R ∧
    out.actions = B+K*(B+1)+ds.length+R
~~~

~~~lean
theorem correctNote_exact (neg : Bool) (old ds : List Bool) (c : Bool) (place high : Nat) :
    let out := correctNote neg old ds c place high
    out.result = correct neg old ds c ∧
    out.high = if sigWidth out.result.digits > 0 then place + sigWidth out.result.digits else high
~~~

~~~lean
theorem roundsNote_exact (ds xs old q : List Bool) (sgn : Bool) (qw : Nat)
  (hw : qw = sigWidth q) :
  let out := roundsNote ds xs old sgn q qw
  out.result = rounds ds xs old sgn q ∧ out.qw = sigWidth out.result.q ∧
    out.rwid = sigWidth out.result.r
~~~

~~~lean
theorem divideNote_exact (n ds : List Bool) :
    let r := divideNote n ds
    r.result = divide n ds ∧ r.qw = sigWidth r.result.q ∧ r.rwid = sigWidth r.result.r
~~~

~~~lean
theorem retainedNote_eq (n ds : List Bool) : retainedNote n ds = retained n ds
~~~

~~~lean
theorem sweep_trace (s : Bool) (old ds : List Bool) (p c l : Bool) :
  let r := sweep s old ds p c l
  r.events.length = r.actions ∧ r.events.map ColumnEvent.written = r.digits ∧
    ∀ e ∈ r.events, e.localOK
~~~

~~~lean
theorem correction_trace (s : Bool) (old ds : List Bool) (c : Bool) :
  let r := correct s old ds c
  r.events.length = r.actions ∧ r.events.map ColumnEvent.written = r.digits ∧
    ∀ e ∈ r.events, e.localOK
~~~

~~~lean
theorem tagRipple_length (es : List ColumnEvent) (f : Bool) :
  (tagRipple es f).length = es.length
~~~

~~~lean
theorem roundActions_count (ds xs old q : List Bool) (sgn : Bool) :
  (roundActions ds xs old sgn).length = (rounds ds xs old sgn q).actions
~~~

~~~lean
theorem passActions_count (n ds : List Bool) :
  (passActions n ds).length = (divide n ds).actions
~~~

~~~lean
theorem wholeActions_count (n ds : List Bool)
    (h : ds.length ≤ n.length) (hd : lastBit ds false = true) (hne : ds ≠ []) :
    (wholeActions n ds).length = cloudReserve n.length ds.length ∧
    ∀ t : Nat, ((wholeActions n ds).take t).length ≤ cloudReserve n.length ds.length
~~~

~~~lean
theorem highest_one_width (xs : List Bool) (l : Bool)
    (hn : xs ≠ []) (h : lastBit xs l = true) : sigWidth xs = xs.length
~~~

~~~lean
theorem canonical_input (xs : List Bool)
    (hc : xs=[false] ∨ (xs ≠ [] ∧ lastBit xs false = true)) :
  canonWidth xs = xs.length
~~~

~~~lean
theorem field_capacity (a b p : Nat)
    (ha : b ≤ a) (hb : b≥1) (hp : 2*(a+b+2) < 2^p) :
    a < 2^p ∧ b+1 < 2^p ∧ a-b+1 < 2^p ∧ a+4 < 2^p
~~~

~~~lean
theorem local_state_capacity (sgn prev d c old : Bool) :
    (bit sgn*4+bit prev+bit d+bit c)*2+bit old < 16
~~~

~~~lean
theorem overwrite_capacity (B j : Nat) (hj : j≤B) :
  j+(B-j)=B
~~~

~~~lean
theorem shortDivision_correct (n ds : List Bool)
    (h : n.length < ds.length) (hn : ds ≠ []) (hd : lastBit ds false = true) :
    value n.reverse = value ds * value (shortDivision n).q + value (shortDivision n).r ∧
    value (shortDivision n).r < value ds
~~~

~~~lean
theorem qTrace_append (a b : List Action) : qTrace (a++b)=qTrace a++qTrace b
~~~

~~~lean
theorem rTrace_append (a b : List Action) : rTrace (a++b)=rTrace a++rTrace b
~~~

~~~lean
theorem qTrace_tag (es : List ColumnEvent) (f : Bool) : qTrace (tagRipple es f)=[]
~~~

~~~lean
theorem rTrace_tag (es : List ColumnEvent) (f : Bool) : rTrace (tagRipple es f)=[]
~~~

~~~lean
theorem qTrace_correction (es : List ColumnEvent) (f : Bool) :
    qTrace (es.map (Action.remainder f))=[]
~~~

~~~lean
theorem rTrace_correction (es : List ColumnEvent) (f : Bool) :
    rTrace (es.map (Action.remainder f))=es.map ColumnEvent.written
~~~

~~~lean
theorem roundActions_decode (ds xs old q : List Bool) (sgn : Bool) :
  let trace := roundActions ds xs old sgn
  let out := rounds ds xs old sgn q
  out.q = (qTrace trace).reverse ++ q ∧ out.r = rTrace trace
~~~

~~~lean
theorem qTrace_load (xs : List Bool) : qTrace (xs.map Action.loadDigit)=[]
~~~

~~~lean
theorem rTrace_load (xs : List Bool) : rTrace (xs.map Action.loadDigit)=[]
~~~

~~~lean
theorem passActions_decode (n ds : List Bool) :
  (divide n ds).q = (qTrace (passActions n ds)).reverse ∧
  (divide n ds).r = rTrace (passActions n ds)
~~~

~~~lean
theorem retained_normalized (n ds : List Bool)
    (h : ds.length ≤ n.length) (hd : lastBit ds false = true) (hne : ds ≠ []) :
    let dry := divide n ds
    let out := retainedNote n ds
    out.q.length = canonWidth dry.q ∧ out.r.length = canonWidth dry.r
~~~

~~~lean
theorem size_erasure (ds xs old q : List Bool) (sgn : Bool) (qw : Nat) :
  let x := roundsSize ds xs old sgn qw
  let y := roundsNote ds xs old sgn q qw
  x.qw = y.qw ∧ x.rwid = y.rwid ∧ x.actions = y.result.actions
~~~

~~~lean
theorem divideSize_exact (n ds : List Bool) :
    let x := divideSize n ds
    let y := divideNote n ds
    x.qw = y.qw ∧ x.rwid = y.rwid ∧ x.actions = y.result.actions
~~~

~~~lean
theorem action_unit (a : Action) (p : Phase) (inside : Bool) :
  let x := a.access p inside
  x.nRead ≤ 1 ∧ x.dRead ≤ 1 ∧ x.bufRead ≤ 1 ∧ x.scratchWrite+x.formed ≤ 1
~~~

~~~lean
theorem slotTrace_exact (xs : List Bool) (w : Nat) :
  (slotTrace xs w).length = (emitSlots xs w).2 ∧
  formedDigits (slotTrace xs w) = (emitSlots xs w).1
~~~

~~~lean
theorem retained_trace (n ds : List Bool)
    (h : ds.length ≤ n.length) (hd : lastBit ds false = true) (hne : ds ≠ []) :
    retainedTraceCount n ds =
      (ds.length+1)+(n.length-ds.length+1)*(ds.length+2)+ds.length+n.length+4
~~~

~~~lean
theorem correctEmit_exact (neg : Bool) (old ds : List Bool) (c : Bool) (w : Nat) :
    let out := correctEmit neg old ds c w
    out.1 = (correct neg old ds c).digits.take w ∧ out.2 = (correct neg old ds c).actions
~~~

~~~lean
theorem qTrace_round_length (ds xs old : List Bool) (sgn : Bool) :
  (qTrace (roundActions ds xs old sgn)).length = xs.length
~~~

~~~lean
theorem roundsEmit_exact (ds xs old : List Bool) (sgn : Bool) (k qw rw : Nat)
    (hk : k=xs.length) :
    let o := roundsEmit ds xs old sgn k qw rw
    let trace := roundActions ds xs old sgn
    o.qHigh = (qTrace trace).drop (k-qw) ∧ o.r = (rTrace trace).take rw ∧
    o.actions = trace.length
~~~

~~~lean
theorem emitPass_exact (n ds : List Bool) (qw rw : Nat)
    (hq : qw≤(divide n ds).q.length) :
    let out := emitPass n ds qw rw
    out.q = (divide n ds).q.take qw ∧ out.r = (divide n ds).r.take rw ∧
      out.actions = (divide n ds).actions
~~~

~~~lean
theorem twoPass_same (n ds : List Bool)
    (h : ds.length ≤ n.length) (hd : lastBit ds false = true) (hne : ds ≠ []) :
    let out := twoPass n ds
    out.q = (retainedNote n ds).q ∧ out.r = (retainedNote n ds).r ∧
    out.actions = cloudReserve n.length ds.length
~~~
