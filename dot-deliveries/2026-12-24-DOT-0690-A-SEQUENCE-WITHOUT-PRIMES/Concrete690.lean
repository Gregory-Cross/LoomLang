import CoverFib690
namespace CoverFib690
set_option maxHeartbeats 50000000
set_option maxRecDepth 100000
def rowCheck (a b M:Nat)(r:Row):Bool:=@decide (RowGood a b M r) (by unfold RowGood;infer_instance)
def coverCheck (M:Nat)(rs:List Row):Bool:=(List.range M).all fun i=>rs.any fun r=>i%r.s==r.r
def tableCheck (a b M:Nat)(rs:List Row):Bool:=
  decide (0<M) && rs.all (rowCheck a b M) && coverCheck M rs

theorem tableCheck_sound {a b M:Nat}{rs:List Row}(h:tableCheck a b M rs=true):Accepted a b M rs:=by
  simp only [tableCheck,Bool.and_eq_true,decide_eq_true_eq] at h
  obtain ⟨⟨hM,hrows⟩,hcover⟩:=h
  refine ⟨hM,?_,?_⟩
  · intro r hr
    have hc:=List.all_eq_true.mp hrows r hr
    unfold rowCheck at hc
    exact @of_decide_eq_true (RowGood a b M r) (by unfold RowGood;infer_instance) hc
  · intro i hi
    have hc:=List.all_eq_true.mp hcover i (List.mem_range.mpr hi)
    obtain ⟨r,hr,hp⟩:=List.any_eq_true.mp hc
    exact ⟨r,hr,beq_iff_eq.mp hp⟩

theorem check_no_prime {a b M:Nat}{rs:List Row}(h:tableCheck a b M rs=true)(n:Nat):
    ¬PrimeNat (term a b n):=accepted_no_prime (tableCheck_sound h) n
def a : Nat := 2807240916209230752435001593404885846406342607522448611849
def b : Nat := 2831964428971149661297894538336282237278444248121500742506
def M : Nat := 720
def rows : List Row := [⟨2,1,3⟩,
  ⟨3,1,4⟩,
  ⟨5,2,5⟩,
  ⟨7,0,8⟩,
  ⟨11,6,10⟩,
  ⟨17,2,9⟩,
  ⟨19,17,18⟩,
  ⟨23,3,24⟩,
  ⟨31,18,30⟩,
  ⟨41,4,20⟩,
  ⟨47,15,16⟩,
  ⟨61,14,15⟩,
  ⟨107,8,36⟩,
  ⟨181,5,90⟩,
  ⟨241,30,120⟩,
  ⟨541,41,90⟩,
  ⟨1103,39,48⟩,
  ⟨1601,10,80⟩,
  ⟨2161,20,40⟩,
  ⟨2521,54,60⟩,
  ⟨3041,50,80⟩,
  ⟨8641,98,360⟩,
  ⟨20641,110,120⟩,
  ⟨103681,62,72⟩,
  ⟨109441,23,45⟩]
theorem concrete_checked : tableCheck a b M rows=true := by decide +kernel
theorem concrete_coprime : Nat.gcd a b=1 := by decide +kernel
theorem concrete_no_prime (n:Nat) : ¬PrimeNat (term a b n) := check_no_prime concrete_checked n
#print axioms tableCheck_sound
#print axioms concrete_checked
#print axioms concrete_coprime
#print axioms concrete_no_prime
end CoverFib690
