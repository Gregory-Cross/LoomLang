import Shelf4.Colours.Price.ColourErrors
import Shelf4.Colours.Price.ColourTyped
import Shelf4.Colours.Price.ColourMath
set_option linter.all false
set_option linter.deprecated false
namespace LoomE4.Colour631
open PackedColour Colour631Graph
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false
def enc (n k:Nat)(rs cs qs:List Nat):Value :=
 .tuple [.nat n,.nat k,graphVal rs,graphVal cs,graphVal qs]
def Evidence (n k:Nat)(rs cs qs:List Nat):Prop :=
 rs.length=n ∧ cs.length=n ∧ qs.length=k ∧ k≤n ∧
 (∀ r∈rs,r<2^n) ∧ (∀ i<n,bit rs i i=false) ∧
 (∀ i j,i<n→j<n→bit rs i j=bit rs j i) ∧
 (∀ c∈cs,c<k) ∧
 (∀ i j,i<n→j<n→bit rs i j=true→cs.getD i 0≠cs.getD j 0) ∧
 (∀ q∈qs,q<n) ∧ qs.Pairwise (fun i j=>i<j ∧ bit rs i j=true)
def Good (x:Value):Prop := ∃ n k rs cs qs,x=enc n k rs cs qs ∧ Evidence n k rs cs qs
theorem members_extract (xs:List Value)(N I:Nat)(hlen:xs.length=I)(h:membersCode (.tuple xs) N I=1):
 ∃ rs:List Nat,.tuple xs=graphVal rs ∧ rs.length=I := by
 have hh:∀ v∈xs,∃ r:Nat,v=.nat r:=by
   intro v hv
   obtain ⟨i,hi,he⟩:=List.mem_iff_getElem.mp hv
   obtain ⟨r,hr,_⟩:=(members_success (.tuple xs) N I).mp h i (by omega)
   simp [getV,getEvent,List.getElem?_eq_getElem hi,he] at hr
   exact ⟨r,hr⟩
 obtain ⟨rs,hrs⟩:=extract_nat_list xs hh
 have he:rs.length=I:=by simpa [hrs] using hlen
 exact ⟨rs,by simp [graphVal,hrs],he⟩
theorem colours_extract (xs:List Value)(K I:Nat)(hlen:xs.length=I)(h:coloursCode (.tuple xs) K I=1):
 ∃ rs:List Nat,.tuple xs=graphVal rs ∧ rs.length=I := by
 have hh:∀ v∈xs,∃ r:Nat,v=.nat r:=by
   intro v hv
   obtain ⟨i,hi,he⟩:=List.mem_iff_getElem.mp hv
   obtain ⟨r,hr,_⟩:=(colours_success (.tuple xs) K I).mp h i (by omega)
   simp [getV,getEvent,List.getElem?_eq_getElem hi,he] at hr
   exact ⟨r,hr⟩
 obtain ⟨rs,hrs⟩:=extract_nat_list xs hh
 have he:rs.length=I:=by simpa [hrs] using hlen
 exact ⟨rs,by simp [graphVal,hrs],he⟩
theorem rawGood_iff_good (x:Value):RawGood x ↔ Good x := by
 constructor
 · rintro ⟨n,k,gs,cs,qs,rfl,hgs,hcs,hqs,hkn,ht⟩
   obtain ⟨hr,hg,hc,hcg,hm,hqg⟩:=(tail_yes n k (.tuple gs) (.tuple cs) (.tuple qs)).1 ht
   obtain ⟨rs,hG,hlenr,hrange⟩:=rows_extract gs n hgs hr
   obtain ⟨cv,hC,hlenc⟩:=colours_extract cs k n hcs hc
   obtain ⟨qv,hQ,hlenq⟩:=members_extract qs n k hqs hm
   rw [hG] at hg
   rw [hC] at hc
   rw [hG,hC] at hcg
   rw [hQ] at hm
   rw [hG,hQ] at hqg
   obtain ⟨hd,hs⟩:=(graph_typed rs n hlenr).1 hg
   have hcr:∀ c∈cv,c<k:=(colours_typed cv k n hlenc).1 hc
   have hmr:∀ q∈qv,q<n:=(members_typed qv n k hlenq).1 hm
   have hproper:=(colourGraph_typed rs cv n hlenr hlenc hd hs).1 hcg
   have hclique:=(cliqueGraph_typed rs qv n k hlenr hlenq hmr).1 hqg
   exact ⟨n,k,rs,cv,qv,by simp [enc,hG,hC,hQ],hlenr,hlenc,hlenq,hkn,hrange,hd,hs,hcr,hproper,hmr,hclique⟩
 · rintro ⟨n,k,rs,cs,qs,rfl,hr,hc,hq,hkn,hrange,hd,hs,hcr,hproper,hmr,hclique⟩
   refine ⟨n,k,rs.map Value.nat,cs.map Value.nat,qs.map Value.nat,rfl,by simp [hr],by simp [hc],by simp [hq],hkn,?_⟩
   change tailCode n k (graphVal rs) (graphVal cs) (graphVal qs)=1
   exact (tail_yes n k _ _ _).2 ⟨(rows_typed rs n hr).2 hrange,(graph_typed rs n hr).2 ⟨hd,hs⟩,
   (colours_typed cs k n hc).2 hcr,(colourGraph_typed rs cs n hr hc hd hs).2 hproper,
   (members_typed qs n k hq).2 hmr,(cliqueGraph_typed rs qs n k hr hq hmr).2 hclique⟩
theorem actual_yes (x:Value):
 (∃ σ p o,Runs program σ x p o ∧ o.result=.returned (.nat 1)) ↔ Good x :=
 (yes_iff_actual x).trans (rawGood_iff_good x)
theorem evidence_tight {n k:Nat}{rs cs qs:List Nat}(he:Evidence n k rs cs qs):
 (∃ f,_root_.Colour626.Proper n k (bit rs) f) ∧
 ∀ l<k, ¬∃ f,_root_.Colour626.Proper n l (bit rs) f := by
 obtain ⟨hr,hc,hq,hkn,hrange,hd,hs,hcr,hproper,hmr,hclique⟩:=he
 have hp : _root_.Colour626.Proper n k (bit rs) (fun i=>cs.getD i 0) := by
   refine ⟨?_,hproper⟩
   intro i hi
   apply hcr
   exact (mem_iff_getD cs (cs.getD i 0)).2 ⟨i,by omega,rfl⟩
 exact _root_.Colour626.tight ⟨hp,hq,hmr,hclique⟩
end LoomE4.Colour631
