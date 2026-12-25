import PolyPacked685
namespace LoomE4.Poly682.Packed
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

def addPoly : List Nat→List Nat→List Nat
 | [],ys=>ys
 | x::xs,[]=>x::xs
 | x::xs,y::ys=>(x+y)::addPoly xs ys

def scale (c:Nat)(xs:List Nat):List Nat := xs.map (fun x=>c*x)

def product : List Nat→List Nat→List Nat
 | [],_=>[]
 | x::xs,ys=>addPoly (scale x ys) (0::product xs ys)

theorem pack_add (T:Nat)(xs ys:List Nat) :
  pack T (addPoly xs ys)=pack T xs+pack T ys := by
  induction xs generalizing ys with
  | nil => simp [addPoly,pack]
  | cons x xs ih =>
    cases ys with
    | nil => simp [addPoly,pack]
    | cons y ys => simp [addPoly,pack,ih,Nat.mul_add]; omega

theorem pack_scale (T c:Nat)(xs:List Nat) :
  pack T (scale c xs)=c*pack T xs := by
  induction xs with
  | nil => simp [scale,pack]
  | cons x xs ih =>
    change pack T (c*x :: scale c xs)=c*pack T (x::xs)
    simp only [pack,ih,Nat.mul_add]
    rw [Nat.mul_left_comm T c]

theorem pack_product (T:Nat)(xs ys:List Nat):
  pack T (product xs ys)=pack T xs*pack T ys := by
  induction xs with
  | nil => simp [product,pack]
  | cons x xs ih =>
    simp [product,pack_add,pack_scale,pack,ih,Nat.add_mul,Nat.mul_assoc]

theorem addPoly_bound (xs ys:List Nat)(A B:Nat)
    (hx:∀ x∈xs,x≤A)(hy:∀ y∈ys,y≤B):
    ∀ c∈addPoly xs ys,c≤A+B := by
  induction xs generalizing ys with
  | nil =>
    intro c hc
    exact Nat.le_trans (hy c hc) (Nat.le_add_left _ _)
  | cons x xs ih =>
    cases ys with
    | nil =>
      intro c hc
      exact Nat.le_trans (hx c hc) (Nat.le_add_right _ _)
    | cons y ys =>
      intro c hc
      rcases List.mem_cons.mp hc with h|h
      · subst c
        exact Nat.add_le_add (hx x (by simp)) (hy y (by simp))
      · exact ih ys (fun a ha=>hx a (by simp [ha])) (fun b hb=>hy b (by simp [hb])) c h

theorem scale_bound (c A B:Nat)(xs:List Nat)(hc:c≤A)(hx:∀ x∈xs,x≤B):
  ∀ z∈scale c xs,z≤A*B := by
  intro z hz
  obtain ⟨x,hm,rfl⟩:=List.mem_map.mp hz
  exact Nat.mul_le_mul hc (hx x hm)

theorem product_bound (xs ys:List Nat)(A B:Nat)(hx:∀ x∈xs,x≤A)(hy:∀ y∈ys,y≤B):
  ∀ c∈product xs ys,c≤xs.length*(A*B) := by
  induction xs with
  | nil => simp [product]
  | cons x xs ih =>
    have hhead:=scale_bound x A B ys (hx _ (by simp)) hy
    have htail:=ih (fun a ha=>hx a (by simp [ha]))
    have hz:∀ c∈0::product xs ys,c≤xs.length*(A*B) := by
      intro c hc
      rcases List.mem_cons.mp hc with rfl|hh
      · omega
      · exact htail c hh
    intro c hc
    have h0:=addPoly_bound (scale x ys) (0::product xs ys) (A*B) (xs.length*(A*B)) hhead hz c hc
    simp only [List.length_cons,Nat.add_mul,Nat.one_mul]
    omega

/-- Exact carry-free unpack of a packed product with sufficiently large radix.
The caller must verify coefficient bounds and a large enough radix. -/
theorem decodeProduct (T A B:Nat)(xs ys:List Nat)
    (hT:0<T)(hbig:xs.length*(A*B)<T)
    (hx:∀ x∈xs,x≤A)(hy:∀ y∈ys,y≤B):
  lower (pack T xs*pack T ys) T (product xs ys).length=product xs ys := by
  rw [←pack_product]
  exact lowerPack T hT _ (fun c hc=>Nat.lt_of_le_of_lt (product_bound xs ys A B hx hy c hc) hbig)

#print axioms pack_add
#print axioms pack_scale
#print axioms pack_product
#print axioms product_bound
#print axioms decodeProduct
end LoomE4.Poly682.Packed
