import Lean
namespace Poly682

def centered (m a:Int):Int :=
 let r:=a%m
 if 2*r≤m then r else r-m

theorem centered_interval (m a:Int)(hm:0<m):
 -m≤2*centered m a ∧ 2*centered m a≤m:=by
 have h0:=Int.emod_nonneg a (by omega:m≠0)
 have h1:=Int.emod_lt_of_pos a hm
 unfold centered
 dsimp
 split <;> omega

theorem centered_congruent (m a:Int):m∣a-centered m a:=by
 have h:=Int.emod_add_mul_ediv a m
 unfold centered
 dsimp
 split
 · exact ⟨a/m,by omega⟩
 · exact ⟨a/m+1,by rw [Int.mul_add,Int.mul_one];omega⟩

theorem bounded_unique (m H a b:Int)(hm:2*H<m)(ha0:-H≤a)(ha1:a≤H)(hb0:-H≤b)(hb1:b≤H)
 (h:m∣a-b):a=b:=by
 have hH:0≤H:=by omega
 have hm0:0<m:=by omega
 have hz:(a-b).natAbs<m.natAbs:=by omega
 exact Int.sub_eq_zero.mp (Int.eq_zero_of_dvd_of_natAbs_lt_natAbs h hz)

theorem centered_eq_of_bound (m H a:Int)(hm:2*H<m)(ha0:-H≤a)(ha1:a≤H):
 centered m a=a:=by
 have hm0:0<m:=by omega
 have h:=centered_interval m a hm0
 have hdiv:=centered_congruent m a
 have hz:(a-centered m a).natAbs<m.natAbs:=by omega
 exact (Int.sub_eq_zero.mp (Int.eq_zero_of_dvd_of_natAbs_lt_natAbs hdiv hz)).symm

theorem centered_equal_of_congruent (m H a b:Int)(hm:2*H<m)(ha0:-H≤a)(ha1:a≤H)(h:m∣a-b):
 centered m b=a:=by
 have hm0:0<m:=by omega
 have hI:=centered_interval m b hm0
 have hdiv:=Int.dvd_add h (centered_congruent m b)
 have hdiv':m∣a-centered m b:=by
   exact (by omega : a-b + (b-centered m b)=a-centered m b) ▸ hdiv
 have hz:(a-centered m b).natAbs<m.natAbs:=by omega
 exact (Int.sub_eq_zero.mp (Int.eq_zero_of_dvd_of_natAbs_lt_natAbs hdiv' hz)).symm

inductive CoeffCong (m H:Int) : List Int → List Int → Prop
 | nil : CoeffCong m H [] []
 | cons {a b:Int}{as bs:List Int} : (-H≤a ∧ a≤H ∧ m∣a-b) → CoeffCong m H as bs → CoeffCong m H (a::as) (b::bs)

theorem centered_list_of_congruent (m H:Int)(as bs:List Int)(hm:2*H<m)
 (h:CoeffCong m H as bs):
 bs.map (centered m)=as:=by
 induction h with
 | nil=>rfl
 | cons h htail ih=>simp [centered_equal_of_congruent _ _ _ _ hm h.1 h.2.1 h.2.2,ih]

/-- Position-partitions preserve the selected and complementary order separately. -/
inductive Select {α:Type} : List α → List α → List α → Prop
 | nil : Select [] [] []
 | left (a:α) : Select xs ys zs → Select (a::xs) (a::ys) zs
 | right (a:α) : Select xs ys zs → Select (a::xs) ys (a::zs)

def groups {α:Type} : List α → List (List α × List α)
 | [] => [([],[])]
 | a::xs => (groups xs).map (fun yz => (a::yz.1,yz.2)) ++
            (groups xs).map (fun yz => (yz.1,a::yz.2))

theorem groups_complete {α:Type}{xs ys zs:List α}(h:Select xs ys zs):
 (ys,zs)∈groups xs:=by
 induction h with
 | nil=>simp [groups]
 | left a h ih=>exact List.mem_append_left _ (List.mem_map.mpr ⟨_,ih,rfl⟩)
 | right a h ih=>exact List.mem_append_right _ (List.mem_map.mpr ⟨_,ih,rfl⟩)

theorem groups_sound {α:Type}{xs ys zs:List α}(h:(ys,zs)∈groups xs):Select xs ys zs:=by
 induction xs generalizing ys zs with
 | nil=>simp [groups] at h;rcases h with ⟨rfl,rfl⟩;exact .nil
 | cons a xs ih=>
   simp only [groups,List.mem_append,List.mem_map] at h
   rcases h with ⟨⟨y,z⟩,hm,he⟩|⟨⟨y,z⟩,hm,he⟩
   · cases he;exact .left a (ih hm)
   · cases he;exact .right a (ih hm)

theorem groups_length {α:Type}(xs:List α):(groups xs).length=2^xs.length:=by
 induction xs with
 | nil=>rfl
 | cons a xs ih=>simp [groups,ih,Nat.pow_succ];omega

theorem select_size {α:Type}{xs ys zs:List α}(h:Select xs ys zs):
 ys.length+zs.length=xs.length:=by
 induction h <;> simp_all <;> omega

def smallGroups {α:Type}(deg:α→Nat)(k:Nat)(xs:List α):List (List α × List α):=
 (groups xs).filter (fun yz => let d:=(yz.1.map deg).sum; 0<d && d≤k)

theorem smallGroups_complete {α:Type}{xs ys zs:List α}(deg:α→Nat)(k:Nat)
 (h:Select xs ys zs)(h0:0<(ys.map deg).sum)(hk:(ys.map deg).sum≤k):
 (ys,zs)∈smallGroups deg k xs:=by
 simp [smallGroups,groups_complete h,h0,hk]

theorem degree_add {α:Type}{xs ys zs:List α}(deg:α→Nat)(h:Select xs ys zs):
 (ys.map deg).sum+(zs.map deg).sum=(xs.map deg).sum:=by
 induction h <;> simp_all <;> omega

#print axioms bounded_unique
#print axioms centered_equal_of_congruent
#print axioms centered_list_of_congruent
#print axioms groups_complete
#print axioms groups_sound
#print axioms groups_length
#print axioms smallGroups_complete
#print axioms degree_add
end Poly682
