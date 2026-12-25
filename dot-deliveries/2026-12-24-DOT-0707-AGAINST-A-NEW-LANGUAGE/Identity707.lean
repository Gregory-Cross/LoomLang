import Init
theorem twoSquares707 (x y u v : Int) :
    (x*x+y*y)*(u*u+v*v) =
      (x*u+y*v)*(x*u+y*v) + (x*v-y*u)*(x*v-y*u) := by
  grind
#print axioms twoSquares707
