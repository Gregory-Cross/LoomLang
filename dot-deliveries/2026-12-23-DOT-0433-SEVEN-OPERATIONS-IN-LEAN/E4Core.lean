import LoomE3.Names.Run
import SchedulePrice
import Lean.Data.Json
/- SOURCE: 0430 corrected EDITION.md E4-b/c/e and MEMBERS.md.
Typed acquired-operand transactions plus a finite straight-line new-program lane.
The old lane is the original typed E3 run; E4 wire encoding changes are not claimed erased by this model. -/
namespace LoomE4
open LoomE3
open Lean

abbrev Op := LoomSchedule.Op
def Op.text : Op → String
  | .mul => "mul" | .divmod => "divmod" | .shl => "shl" | .shr => "shr"
  | .band => "and" | .bor => "or" | .bxor => "xor"

def Op.parse : String → Option Op
  | "mul" => some .mul | "divmod" => some .divmod | "shl" => some .shl
  | "shr" => some .shr | "and" => some .band | "or" => some .bor | "xor" => some .bxor
  | _ => none

abbrev Policy := LoomSchedule.Policy

/-- Mathematical value row, uses the same source as the digit proof. -/
def answer (op : Op) (x y : Nat) : Value :=
  match LoomSchedule.mathematical op x y with
  | .natural n => .nat n
  | .pair q r => .tuple [.nat q,.nat r]

def consCharge : Value → Nat
  | .nat n => bits n
  | .tuple [.nat q,.nat r] => 3+bits q+bits r
  | _ => 0

structure Header where
  kind : String
  width : Nat
  zeroAtOne : Bool := false
deriving Inhabited, Repr, DecidableEq
def Header.h (a : Header) : Nat := if a.kind == "natural" then a.width else 1

def header : Value → Header
  | .nat n => ⟨"natural",bits n,n == 0⟩
  | .tuple _ => ⟨"tuple",0,false⟩
  | .case _ _ _ => ⟨"case",0,false⟩

structure Price where
  row : String
  route : String
  R : Nat
  p : Nat
  T : Nat
  gamma : Nat
  work : Nat
  sized : Bool
  known : Option Nat
  headerSize : Bool := false
deriving Inhabited, Repr

def lowAmount (b : Nat) := if b = 1 then 0 else 2^(b-1)
def highAmount (b : Nat) := 2^b-1

def mkPrice (row route : String) (a b R p T gamma : Nat) (sized : Bool)
    (known : Option Nat := none) (hs := false) : Price :=
  ⟨row,route,R,p,T,gamma,a+b+R+T+gamma,sized,known,hs⟩

/-- Header-only quote. Certification is tested before expansion, and yields no numeric quote. -/
def certified (op : Op) (x y : Header) (W : Nat) : Bool :=
  x.kind == "natural" && y.kind == "natural" && op == .shl && y.width ≥ bits W + 2

def quote (pol : Policy) (op : Op) (x y : Header) (W : Nat) : Option Price :=
  if x.kind != "natural" || y.kind != "natural" then
    some ⟨op.text++".wrong-kind","wrong-kind",0,0,0,1,x.h+y.h+1,false,some 0,false⟩
  else if certified op x y W then none
  else
    let a := x.width
    let b := y.width
    let p := bits (2*(a+b+2))
    let R := LoomSchedule.room op a b y.zeroAtOne
    let gamma := LoomSchedule.gamma pol op a b y.zeroAtOne
    some (match op with
      | .mul => mkPrice "mul.natural" "natural-mul" a b R p (8*p) gamma true
      | .divmod =>
        if y.zeroAtOne then mkPrice "divmod.zero" "divmod-zero" a b R p 0 gamma false (some 3)
        else if a < b then mkPrice "divmod.short" "divmod-short" a b R p (8*p) gamma false (some (a+4))
        else
          let B := b+1
          mkPrice "divmod.funded" "divmod-funded" a b R p (B+8*p) gamma true
      | .shl =>
        let p := bits (2*(R+2))
        mkPrice "shl.natural" "natural-shl" a b R p (4*p) gamma true
      | .shr =>
        let p := bits (2*(a+2))
        if b > bits a then mkPrice "shr.natural" "natural-shr" a b R p (4*p) gamma true (some 1) true
        else mkPrice "shr.natural" "natural-shr" a b R p (4*p) gamma true
      | .band | .bor | .bxor =>
        mkPrice (op.text++".natural") ("natural-"++op.text) a b R p (4*p) gamma true)

/-- Possible width set: separate symbolic power endpoints on the certified shift route.
   A symbolic endpoint denotes max(0, 2^power + plus - minus).
   The evaluator does not expand it on that route. -/
inductive Endpt where
  | number (n : Nat)
  | sym (power plus minus : Nat)
deriving Inhabited, Repr

def Endpt.capped (e : Endpt) (C : Nat) : Endpt :=
  match e with
  | .number n => .number (n-C)
  | .sym k a z => if k ≥ bits (C+z) then .sym k a (z+C)
    else if 2^k+a ≤ C+z then .number 0 else .sym k a (z+C)
/-- Compare only when the power is bounded by a finite input's width. -/
def Endpt.isZero : Endpt → Bool
  | .number n => n == 0
  | .sym k a z => k < bits z && 2^k+a ≤ z

inductive Widths where
  | set (members : List Nat)
  | interval (lo hi : Endpt)
  | pointInterval (point : Nat) (lo hi : Endpt)
deriving Inhabited, Repr

def set2 (x y : Nat) : Widths := if x = y then .set [x] else .set [min x y,max x y]
def interval (x y : Nat) : Widths := .interval (.number x) (.number y)

def evidence (op : Op) (a b : Nat) (cert : Bool) : Widths :=
  match op with
  | .mul => if min a b = 1 then set2 1 (max a b) else set2 (a+b-1) (a+b)
  | .divmod => if b = 1 then interval (a+4) (a+4) else interval 5 (a+4)
  | .shl =>
    if cert then
      if a = 1 then .pointInterval 1 (.sym (b-1) 1 0) (.sym b 1 1)
      else .interval (.sym (b-1) a 0) (.sym b a 1)
    else if a ≠ 1 then interval (a+lowAmount b) (a+highAmount b)
    else if b = 1 then interval 1 2
    else .pointInterval 1 (.number (1+lowAmount b)) (.number (1+highAmount b))
  | .shr => if b > bits a then interval 1 1
            else interval (max 1 (a-highAmount b)) (max 1 (a-lowAmount b))
  | .band => if a = b then .set [a] else interval 1 (min a b)
  | .bor => .set [max a b]
  | .bxor => if a ≠ b then .set [max a b] else interval 1 (max 1 (a-1))

def Widths.image (s : Widths) (C : Nat) : Widths :=
  match s with
  | .set [a,b] => set2 (a-C) (b-C)
  | .set xs => .set (xs.map (·-C))
  | .interval l h => .interval (l.capped C) (h.capped C)
  | .pointInterval n l h =>
    let l' := l.capped C
    let h' := h.capped C
    if n-C = 0 && l'.isZero then .interval (.number 0) h'
    else .pointInterval (n-C) l' h'

def Widths.exact : Widths → Option Nat
  | .set [n] => some n
  | .interval (.number l) (.number h) => if l=h then some l else none
  | _ => none

structure Range where
  position : Nat
  first : Nat
  last : Nat
  sweep : String
deriving Repr, DecidableEq, ToJson

def Range.up (pos w : Nat) (s : String) : Range := ⟨pos,0,w-1,s⟩
def Range.down (pos w : Nat) (s : String) : Range := ⟨pos,w-1,0,s⟩

def fullColumns (a b : Nat) : List Range := [Range.up 1 a "column",Range.up 2 b "column"]

def divRanges (x y : Nat) : List Range :=
  [Range.down 1 (bits x) "dividend",Range.down 2 (bits y) "compare"] ++
    (if x/y>0 then [Range.up 2 (bits y) "subtract"] else [])

def boolSize (t a b c : Nat) : List Range :=
  (if c ≤ min t a then [⟨1,min t a-1,c-1,"column"⟩] else []) ++
  (if c ≤ min t b then [⟨2,min t b-1,c-1,"column"⟩] else [])

def sizeRanges (op : Op) (x y : Nat) (q : Price) (c : Nat) : Option (List Range) :=
  if !q.sized || q.headerSize then none else some (match op with
  | .mul => fullColumns (bits x) (bits y)
  | .divmod => divRanges x y
  | .shl => [Range.down 2 (bits y) "amount"] ++ (if bits x=1 then [⟨1,0,0,"zero-test"⟩] else [])
  | .shr => [Range.down 2 (bits y) "amount"]
  | .band | .bor | .bxor => boolSize q.R (bits x) (bits y) c)

def emitRanges (op : Op) (x y : Nat) (_q : Price) (c : Nat) : Option (List Range) :=
  match op with
  | .mul => some (fullColumns (min (bits x) c) (min (bits y) c))
  | .divmod =>
    if y=0 then none else if bits x < bits y then some [Range.down 1 (bits x) "remainder-emission"]
    else some (divRanges x y)
  | .shl => some (if x=0 then [] else [Range.up 1 (bits x) "copy"])
  | .shr => some (if y ≥ bits x then [] else [⟨1,y,bits x-1,"copy"⟩])
  | .band | .bor | .bxor => some (fullColumns (min (bits x) c) (min (bits y) c))

/-- Reference graph for the tested expression lane, with old E3 value contents. -/
structure V where
  content : Value
  ref : String
  slots : List String := []
deriving Repr

def V.nat (ref : String) (n : Nat) : V := ⟨.nat n,ref,[]⟩
def name (n : Nat) : String := "formed:"++toString n

structure Formed where
  ref : String
  kind : String
  natural : Option Nat
  slots : List String := []
deriving Repr, ToJson

def formNat (n k : Nat) : Formed := ⟨name k,"natural",some n,[]⟩

/-- Proposed role ordering on positive division, all assigned on Commit. -/
def publication (op : Op) (x y : V) (k : Nat) : V × List Formed :=
  match x.content,y.content with
  | .nat a,.nat b =>
    if op = .divmod then
      if b=0 then
        let slots := ["canonical:natural-zero",x.ref]
        (⟨answer op a b,name k,slots⟩,[⟨name k,"tuple",none,slots⟩])
      else
        let slots := [name k,name (k+1)]
        (⟨answer op a b,name (k+2),slots⟩,
           [formNat (a/b) k,formNat (a%b) (k+1),⟨name (k+2),"tuple",none,slots⟩])
    else
      let z := answer op a b
      match z with
      | .nat n => (V.nat (name k) n,[formNat n k])
      | _ => (⟨z,name k,[]⟩,[])
  | _,_ => (⟨Value.none,"builtin:none",[]⟩,[])

inductive Hook where | none | beforeQuote | hold | commit deriving Inhabited, DecidableEq, Repr
structure Record where
  row : String
  phases : List String
  requested : Option Nat × Option Nat
  quoteRequest : Option Nat × Option Nat
  deficits : Option Nat × Option Nat
  before : Pair
  settled : Pair
  debit : Pair
  held : List Pair
  released : Option Pair
  stop : String
  size : Option (List Range)
  emission : Option (List Range)
  S : Option Widths
  D : Option Widths
  result : Option V
  forms : List Formed
  nextName : Nat
deriving Repr

def transaction (pol : Policy) (op : Op) (x y : V) (b : Pair) (k : Nat) (hook : Hook) : Record :=
  let base : Record := ⟨"",[],(none,none),(none,none),(none,none),b,b,⟨0,0⟩,[],none,"",none,none,none,none,none,[],k⟩
  if hook = .beforeQuote then {base with stop := "before-quote"}
  else
    let hx := header x.content
    let hy := header y.content
    let a := hx.width
    let d := hy.width
    match quote pol op hx hy b.W with
    | none =>
      let S := evidence op a d true
      let D := S.image b.C
      {base with row := "shl.natural", phases := ["Quote","WorkCheck"], deficits := (none,D.exact), S := some S,D := some D,stop := "work"}
    | some q =>
      let qr := (some q.work,if q.sized then none else q.known)
      let check := if q.sized || q.known == some 0 then "WorkCheck" else "PairCheck"
      let start := {base with row := q.row, phases := ["Quote",check], requested := qr,quoteRequest := qr}
      if b.W < q.work then
        if q.sized then
          let S := evidence op a d false
          let D := S.image b.C
          {start with requested := (some q.work,S.exact), deficits := (some (q.work-b.W),D.exact), S := some S, D := some D, stop := "work"}
        else {start with deficits := (some (q.work-b.W),some (q.known.getD 0-b.C)),stop := "work"}
      else
        let (result,forms) := publication op x y k
        let c := if q.known.isSome then q.known.getD 0 else consCharge result.content
        let amount : Pair := ⟨q.work,c⟩
        let sr := match x.content,y.content with
          | .nat m,.nat n => sizeRanges op m n q c
          | _,_ => none
        let sizedPhases := if q.sized then ["WorkHold"] ++ (if q.headerSize then [] else ["SizePass"]) else []
        let holds : List Pair := if q.sized then [⟨q.work,0⟩] else []
        let measured := {start with phases := start.phases++sizedPhases, requested := (some q.work,some c), size := sr, held := holds}
        if b.C < c then
          if q.sized then
            {measured with phases := measured.phases++["ConstructionCheck","Release"], deficits := (some 0,some (c-b.C)),released := some ⟨q.work,0⟩,stop := "construction"}
          else {measured with deficits := (some 0,some (c-b.C)),stop := "construction"}
        else if hook = .hold then
          {measured with phases := measured.phases++["FullHold","HostStop","Release"],deficits := (some 0,some 0),held := holds++[amount],released := some amount,stop := "hold"}
        else
          let er := match x.content,y.content with
            | .nat m,.nat n => emitRanges op m n q c
            | _,_ => none
          {measured with phases := measured.phases++["FullHold","Stage","Commit"], deficits := (some 0,some 0),held := holds++[amount], settled := ⟨b.W-q.work,b.C-c⟩,debit := amount,stop := if hook = .commit then "commit" else "", emission := er,result := some result,forms := forms,nextName := k+forms.length}

/-- Exact old-model preservation by a typed tagged extension. Not a full a4-pair wire theorem. -/
inductive Program4 where
  | old (program : Program)
  | operation (op : Op)
inductive Outcome4 where
  | old (outcome : Names.NOutcome Nat)
  | operation (record : Record)

def run4 (D : Names.Catalogue) (p : Program4) (σ : Schedule) (input : Value)
    (grant : Pair) (pol : Policy) (x y : V) (hook : Hook) : Outcome4 :=
  match p with
  | .old P => .old (Names.newRun D P σ input grant)
  | .operation op => .operation (transaction pol op x y grant 1 hook)

theorem old_preserved (D : Names.Catalogue) (P : Program) (σ : Schedule) (input : Value)
    (grant : Pair) (pol : Policy) (x y : V) (hook : Hook) :
    run4 D (.old P) σ input grant pol x y hook = .old (Names.newRun D P σ input grant) := rfl

theorem old_erasure (D : Names.Catalogue) (P : Program) (σ : Schedule) (input : Value)
    (grant : Pair) :
    (Names.newRun D P σ input grant).erase = outcome P σ input grant :=
  Names.newRun_erase D P σ input grant

end LoomE4
