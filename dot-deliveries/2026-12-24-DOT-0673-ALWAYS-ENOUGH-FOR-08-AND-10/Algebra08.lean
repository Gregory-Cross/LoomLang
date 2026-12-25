import Init
namespace Grant673
set_option linter.unusedSimpArgs false
/- Pure arithmetic transcription of the bound source fragment from Cost.Size.
No LoomE4 import or claim of an evaluator proof in this module. -/
structure Pair where
 W:Nat
 C:Nat
 deriving Repr,DecidableEq
instance : Add Pair := ⟨fun a b => ⟨a.W+b.W,a.C+b.C⟩⟩
@[simp] theorem pair_add_W (a b:Pair): (a+b).W=a.W+b.W:=rfl
@[simp] theorem pair_add_C (a b:Pair): (a+b).C=a.C+b.C:=rfl
theorem pair_ext {x y:Pair}(h:x.W=y.W)(j:x.C=y.C):x=y:=by cases x;cases y;simp_all
def bits (n:Nat):Nat:=if n=0 then 1 else Nat.log2 n + 1
def times (k : Nat) (a : Pair) : Pair := ⟨k*a.W,k*a.C⟩

structure Tariffs where
  read : Pair
  get : Pair
  length : Pair
  compare : Pair
  productCompare : Pair
  sub : Pair
  add : Pair
  mul : Pair
  divmod : Pair
  shr : Pair
  band : Pair

def tariffs (d : Nat) : Tariffs :=
  let p := bits (2*(2*d+2))
  let p' := bits (2*(3*d+2))
  let compareW := 4*d+4+4*p
  ⟨⟨1,0⟩,⟨d+2,0⟩,⟨d+1,d⟩,⟨compareW,2⟩,⟨max compareW (3*d+4+4*p'),2⟩,
    ⟨5*d+2+4*p,d⟩,⟨5*d+3+4*p,d⟩,⟨d*d+10*d+8*p,2*d⟩,
    ⟨d*d+14*d+13+8*p',2*d+4⟩,⟨3*d+2+4*bits (2*(d+2)),d⟩,
    ⟨d+4+4*bits (2*(d+3)),1⟩⟩

structure Components where
  check0 : Pair
  check1 : Pair
  check2 : Pair
  leaf : Pair
  internal : Pair
  row : Pair
  -- Individual helper-body bounds for source proof, not additional fees.
  mul : Pair
  mmul : Pair
  pow : Pair
  prod : Pair
  powbin : Pair
  powbin_end : Pair
  prod_body : Pair
  prod_end : Pair
  rows_body : Pair
  rows_end : Pair
  prime0 : Pair
  prime1 : Pair
  deriving Repr

/-- Exact frozen static count formula. The extra product comparison is charged by replacing
one ordinary comparison with the maximum envelope, not charged as another comparison. -/
def components (d : Nat) : Components :=
  let t := tariffs d
  let r := t.read
  let g := t.get
  let l := t.length
  let c := t.compare
  let e : Pair := ⟨t.productCompare.W-c.W,0⟩
  let m := times 2 r + t.mul
  let mm := times 4 r + t.mul + t.divmod + g
  let pb := times 20 r + times 3 c + t.band + t.shr
  let pe := times 3 r + c
  let p := times 5 r + times d (pb + times 2 mm) + pe
  let tb := times 15 r + times 2 c + e + t.sub
  let te := times 4 r + c
  let q := times d (tb + m) + te
  let rb := times 74 r + times 14 c + e + times 5 g + t.add + l
  let re := times 5 r + times 2 c
  let pl := times 13 r + times 4 c + l
  let pi := times 50 r + times 10 c + times 2 g + t.sub + times 2 l
  ⟨times 16 r+l+times 2 g+times 2 c,
   times 46 r+times 2 l+times 11 c+e+times 4 g+m,
   times 16 r+times 2 l+times 3 c+times 2 g,
   pl,pi+re+p,rb+m+p+q,
   m,mm,p,q,pb,pe,tb,te,rb,re,pl,pi⟩

def az (d:Nat):Nat:=bits (4*d+4)
def bz (d:Nat):Nat:=bits (6*d+4)
def cz (d:Nat):Nat:=bits (2*d+4)
def ez (d:Nat):Nat:=bits (2*d+6)
def zz (d:Nat):Nat:=max (4*d+4+4*az d) (3*d+4+4*bz d)-(4*d+4+4*az d)

def check0Short (d:Nat):Pair:=⟨8*az d+11*d+29,d+4⟩
def check1Short (d:Nat):Pair:=⟨d*d+60*d+52*az d+zz d+102,4*d+22⟩
def check2Short (d:Nat):Pair:=⟨16*d+12*az d+34,2*d+6⟩
def leafShort (d:Nat):Pair:=⟨16*az d+17*d+30,d+8⟩
def internalShort (d:Nat):Pair:=⟨4*d^3+66*d^2+d*(28*az d+16*bz d+4*cz d+4*ez d+137)+56*az d+123,9*d^2+18*d+26⟩
def rowShort (d:Nat):Pair:=⟨5*d^3+90*d^2+d*(48*az d+16*bz d+4*cz d+4*ez d+zz d+188)+76*az d+zz d+166,12*d^2+23*d+32⟩
@[simp] theorem eq_az (d:Nat):bits (2*(2*d+2))=az d:=by unfold az;congr 1 <;> omega
@[simp] theorem eq_bz (d:Nat):bits (2*(3*d+2))=bz d:=by unfold bz;congr 1 <;> omega
@[simp] theorem eq_cz (d:Nat):bits (2*(d+2))=cz d:=by unfold cz;congr 1 <;> omega
@[simp] theorem eq_ez (d:Nat):bits (2*(d+3))=ez d:=by unfold ez;congr 1 <;> omega

@[simp] theorem cz_next (d:Nat):cz (d+1)=ez d:=by unfold cz ez;congr 1 <;> omega

theorem check0_eq (d:Nat):(components d).check0=check0Short d:=by
 apply pair_ext <;> simp [components,tariffs,times,check0Short,zz] <;> grind
theorem check1_eq (d:Nat):(components d).check1=check1Short d:=by
 apply pair_ext <;> simp [components,tariffs,times,check1Short,zz] <;> grind
theorem check2_eq (d:Nat):(components d).check2=check2Short d:=by
 apply pair_ext <;> simp [components,tariffs,times,check2Short,zz] <;> grind
theorem leaf_eq (d:Nat):(components d).leaf=leafShort d:=by
 apply pair_ext <;> simp [components,tariffs,times,leafShort,zz] <;> grind
theorem internal_eq (d:Nat):(components d).internal=internalShort d:=by
 apply pair_ext <;> simp [components,tariffs,times,internalShort,zz] <;> grind
theorem row_eq (d:Nat):(components d).row=rowShort d:=by
 apply pair_ext <;> simp [components,tariffs,times,rowShort,zz] <;> grind
def sourceSum (d route L I R:Nat):Pair:=
 let v:=components d
 (if route=0 then v.check0 else if route=1 then v.check1 else v.check2)+times L v.leaf+times I v.internal+times R v.row
def shortSum (d route L I R:Nat):Pair:=
 (if route=0 then check0Short d else if route=1 then check1Short d else check2Short d)+times L (leafShort d)+times I (internalShort d)+times R (rowShort d)
theorem short_eq (d route L I R:Nat):sourceSum d route L I R=shortSum d route L I R:=by simp [sourceSum,shortSum,check0_eq,check1_eq,check2_eq,leaf_eq,internal_eq,row_eq]
#print axioms check0_eq
#print axioms check1_eq
#print axioms check2_eq
#print axioms leaf_eq
#print axioms internal_eq
#print axioms row_eq
#print axioms short_eq
end Grant673
