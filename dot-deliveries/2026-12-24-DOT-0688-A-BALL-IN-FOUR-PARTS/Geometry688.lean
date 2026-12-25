import Ball688

namespace Ball688
set_option maxHeartbeats 2000000
structure Point where
  x : Rat
  y : Rat
  z : Rat

def norm2 (p:Point):Rat:=p.x*p.x+p.y*p.y+p.z*p.z

def distance2 (p q:Point):Rat :=
    (p.x-q.x)*(p.x-q.x)+(p.y-q.y)*(p.y-q.y)+(p.z-q.z)*(p.z-q.z)

def unit (p:Point):Prop := norm2 p≤1

def withinUnit (L:Rat):Prop:=L≤2 ∨ (2≤L ∧ 3*(L-2)*(L-2)≤4)

def baseCone (p:Point):Prop:=0≤p.y+p.z ∧ 0≤p.x+p.z ∧ 0≤p.x+p.y

def flip1 (p:Point):Point:=⟨p.x,-p.y,-p.z⟩
def flip2 (p:Point):Point:=⟨-p.x,p.y,-p.z⟩
def flip3 (p:Point):Point:=⟨-p.x,-p.y,p.z⟩

def flip (i:Fin 4)(p:Point):Point :=
  if i.val=0 then p else if i.val=1 then flip1 p else if i.val=2 then flip2 p else flip3 p

def cone (i:Fin 4)(p:Point):Prop:=baseCone (flip i p)

theorem flip_norm (i:Fin 4)(p:Point):norm2 (flip i p)=norm2 p := by
  unfold flip
  split <;> try rfl
  split <;> try (simp [norm2,flip1]; grind)
  split <;> simp [norm2,flip2,flip3] <;> grind

theorem flip_distance (i:Fin 4)(p q:Point):distance2 (flip i p) (flip i q)=distance2 p q := by
  unfold flip
  split <;> try rfl
  split <;> try (simp [distance2,flip1]; grind)
  split <;> simp [distance2,flip2,flip3] <;> grind

theorem cone_cover (p:Point): ∃ i:Fin 4,cone i p:=by
  by_cases h0:baseCone p
  · exact ⟨0,by simpa [cone,flip] using h0⟩
  by_cases h1:baseCone (flip1 p)
  · exact ⟨1,by simpa [cone,flip] using h1⟩
  by_cases h2:baseCone (flip2 p)
  · exact ⟨2,by simpa [cone,flip] using h2⟩
  · refine ⟨3,?_⟩
    change baseCone (flip3 p)
    simp [baseCone,flip1,flip2,flip3] at *
    grind

theorem base_diameter (p q:Point)(hp:unit p)(hq:unit q)
    (hc:baseCone p)(hd:baseCone q):withinUnit (distance2 p q):=by
  rcases p with ⟨x,y,z⟩
  rcases q with ⟨u,v,w⟩
  unfold unit norm2 at hp hq
  unfold baseCone at hc hd
  change 0≤y+z ∧ 0≤x+z ∧ 0≤x+y at hc
  change 0≤v+w ∧ 0≤u+w ∧ 0≤u+v at hd
  change x*x+y*y+z*z≤1 at hp
  change u*u+v*v+w*w≤1 at hq
  let a:Rat:=(y+z)/2
  let b:Rat:=(x+z)/2
  let c:Rat:=(x+y)/2
  let d:Rat:=(v+w)/2
  let e:Rat:=(u+w)/2
  let f:Rat:=(u+v)/2
  have ha:0≤a:=by dsimp [a]; grind
  have hb:0≤b:=by dsimp [b]; grind
  have hc':0≤c:=by dsimp [c]; grind
  have hd':0≤d:=by dsimp [d]; grind
  have he:0≤e:=by dsimp [e]; grind
  have hf:0≤f:=by dsimp [f]; grind
  let D:Rat:=gram (a-d) (b-e) (c-f)
  let S:Rat:=gram (a+d) (b+e) (c+f)
  have hD:D=distance2 ⟨x,y,z⟩ ⟨u,v,w⟩ := by
    dsimp [D,gram,a,b,c,d,e,f,distance2]; grind
  have hsum:D+S=2*(x*x+y*y+z*z+u*u+v*v+w*w):=by
    dsimp [D,S,gram,a,b,c,d,e,f]; grind
  have hsum4:D+S≤4:=by grind
  have hS:0≤S:=gram_nonneg _ _ _
  rw [←hD]
  unfold withinUnit
  by_cases h:D≤2
  · exact Or.inl h
  · right
    have hD2:2≤D:=by grind
    have hSD:S≤D:=by grind
    have hbox:=box_bound (a-d) (b-e) (c-f) (a+d) (b+e) (c+f)
      (by constructor <;> grind) (by constructor <;> grind) (by constructor <;> grind) hSD
    change 3*(D-S)*(D-S)≤(D+S)*(D+S) at hbox
    have hsquare:=sq_le (show 0≤D+S by grind) hsum4
    have hle:2*(D-2)≤D-S:=by grind
    have hsq:=sq_le (show 0≤2*(D-2) by grind) hle
    have hmul:=Rat.mul_le_mul_of_nonneg_left hsq (show 0≤(3:Rat) by decide)
    exact ⟨hD2,by grind⟩

theorem cone_diameter (i:Fin 4)(p q:Point)(hp:unit p)(hq:unit q)
    (hc:cone i p)(hd:cone i q):withinUnit (distance2 p q):=by
  have hp':unit (flip i p):=by unfold unit at *; rwa [flip_norm]
  have hq':unit (flip i q):=by unfold unit at *; rwa [flip_norm]
  have h:=base_diameter (flip i p) (flip i q) hp' hq' hc hd
  rwa [flip_distance] at h

-- Classical choice specifies one index even on ties, independent of computability.
noncomputable def chooseCone (p:Point):Fin 4:=Classical.choose (cone_cover p)

theorem chooseCone_mem (p:Point):cone (chooseCone p) p:=Classical.choose_spec (cone_cover p)

theorem rational_ball_partition :
    ∃ colour:Point→Fin 4,∀ p q,unit p→unit q→colour p=colour q→withinUnit (distance2 p q):=by
  refine ⟨chooseCone,?_⟩
  intro p q hp hq he
  exact cone_diameter (chooseCone p) p q hp hq (chooseCone_mem p) (he ▸ chooseCone_mem q)

#print axioms rational_ball_partition
end Ball688
