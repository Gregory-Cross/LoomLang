import SchurOrigValues664
import RupWalk660
namespace LoomE4.Rup660
open RupGraph660 Refutation660 Schur664
set_option maxRecDepth 100000
set_option maxHeartbeats 70000000
set_option linter.unusedSimpArgs false

def full (n c:Nat)(ds:List (List Nat)):List (List Nat):=originals n c ++ ds

theorem append_at_left (xs ys:List (List Nat))(i:Nat)(hi:i<xs.length):
 atR (xs++ys) i=atR xs i := by simp [atR,List.getD_eq_getElem?_getD,List.getElem?_append_left hi]
theorem append_at_right (xs ys:List (List Nat))(i:Nat)(hi:xs.length≤i):
 atR (xs++ys) i=atR ys (i-xs.length) := by simp [atR,List.getD_eq_getElem?_getD,List.getElem?_append_right hi]

theorem lookup_value (n c i:Nat)(ds:List (List Nat))
 (hlen:(originals n c).length=origCountCode n c)
 (horig:∀j<origCountCode n c,origAtCode n c j=atR (originals n c) j)
 (hi:i<(full n c ds).length):
 program.value 15 [.nat n,.nat c,.nat (origCountCode n c),tableV ds,.nat i]=some (rowV (atR (full n c ds) i)) := by
 rw [value_plain (d:=def_lookup664) rfl rfl]
 by_cases h:i<origCountCode n c
 · have ho:=horig i h
   have he:=append_at_left (originals n c) ds i (by omega)
   simp [body_lookup664,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,original_value,full,he,ho,h,eq_comm]
 · have hl:(full n c ds).length=origCountCode n c+ds.length:=by simp [full,hlen]
   have g:=get_table ds (i-origCountCode n c) (by omega)
   have he:=append_at_right (originals n c) ds i (by omega)
   simp [body_lookup664,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,g,full,he,hlen,h,eq_comm] <;> (intro hb;split at hb <;> omega)

theorem schur_walk_value (n c:Nat)(ds:List (List Nat))(hs:List Nat)(cur fuel j m:Nat)
 (hlen:(originals n c).length=origCountCode n c)
 (horig:∀j<origCountCode n c,origAtCode n c j=atR (originals n c) j)
 (hc:cur≤(full n c ds).length)(hj:j+fuel=hs.length):
 program.value 16 [.nat n,.nat c,.nat (origCountCode n c),tableV ds,rowV hs,.nat j,.nat cur,.nat m]=some (.nat (walkCode (full n c ds) hs cur fuel j m)) := by
 induction fuel generalizing j m with
 | zero=>
   rw [value_plain (d:=def_schurWalk664) rfl rfl]
   simp [body_schurWalk664,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,rowV,lengthEvent,walkCode,show j=hs.length by omega]
 | succ fuel ih=>
   rw [value_plain (d:=def_schurWalk664) rfl rfl]
   have g:=get_row hs j (by omega)
   by_cases h:atN hs j<cur
   · have gg:=lookup_value n c (atN hs j) ds hlen horig (by omega)
     let cl:=atR (full n c ds) (atN hs j)
     let p:=scanCode cl cl.length m 0 0
     have hv:=scan_value cl cl.length m 0 0 (by omega)
     have hn:=ih (j+1) (setBit m p.2) (by omega)
     have hn0:j<hs.length:=by omega
     by_cases h0:p.1=0 <;> by_cases h1:p.1=1 <;> by_cases hf:fuel=0 <;>
     dsimp [p,cl] at hv hn h0 h1 <;>
     simp only [rowV,setBit] at g gg hv hn <;>
     have hLast:(j+1=hs.length)=(fuel=0):=propext (by constructor <;> intro h <;> omega) <;>
     have hMore:(j+1<hs.length)=(fuel≠0):=propext (by constructor <;> intro h <;> omega) <;>
     simp [body_schurWalk664,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,rowV,lengthEvent,g,gg,hv,hn,pair_get0,pair_get1,walkCode,cl,p,h,h0,h1,hf,hn0,hLast,hMore,setBit,eq_comm]
   · have hn0:j<hs.length:=by omega
     simp only [rowV] at g
     simp [body_schurWalk664,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,rowV,lengthEvent,g,walkCode,h,hn0,eq_comm]
     intro hb; split at hb <;> omega

theorem schur_steps_value (n c i fuel:Nat)(ds hs:List (List Nat))
 (hlen:(originals n c).length=origCountCode n c)
 (horig:∀j<origCountCode n c,origAtCode n c j=atR (originals n c) j)
 (hd:i+fuel=ds.length)(hh:ds.length=hs.length):
 program.value 17 [.nat n,.nat c,.nat (origCountCode n c),tableV ds,tableV hs,.nat i,.nat (i+fuel)]=
 some (.nat (stepCode (full n c ds) hs (origCountCode n c) fuel (origCountCode n c+i))) := by
 let oc:=origCountCode n c
 have hl:(full n c ds).length=oc+ds.length:=by simp [full,oc,hlen]
 induction fuel generalizing i with
 | zero=>rw [value_plain (d:=def_schurSteps664) rfl rfl];simp [body_schurSteps664,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,stepCode]
 | succ fuel ih=>
   rw [value_plain (d:=def_schurSteps664) rfl rfl]
   let cl:=atR ds i
   let h:=atR hs i
   have gc:=get_table ds i (by omega)
   have gh:=get_table hs i (by omega)
   have he:atR (full n c ds) (oc+i)=atR ds i:=by
     rw [full,append_at_right (originals n c) ds (oc+i) (by dsimp [oc];omega),hlen]
     congr 1;dsimp [oc];omega
   have hi:oc+i-oc=i:=by omega
   have va:=assume_value cl cl.length 0 (by omega)
   have vw:=schur_walk_value n c ds h (oc+i) h.length 0 (assumeCode cl cl.length 0) hlen horig (by omega) (by omega)
   have vn:=ih (i+1) (by omega)
   have he2:i+1+fuel=i+(fuel+1):=by omega
   rw [he2] at vn
   have he3:oc+(i+1)=oc+i+1:=by omega
   rw [he3] at vn
   by_cases hp:walkCode (full n c ds) h (oc+i) h.length 0 (assumeCode cl cl.length 0)=1 <;>
   dsimp [cl,h,oc] at va vw hp he hi he3 vn <;>
   simp only [rowV] at gc gh va vw <;>
   simp [body_schurSteps664,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,stepCode,gc,gh,va,vw,vn,rowV,lengthEvent,cl,h,oc,he,hi,hp,show i<i+(fuel+1) by omega,eq_comm] <;> (intro hb;split at hb <;> omega)

#print axioms lookup_value
#print axioms schur_walk_value
#print axioms schur_steps_value
end LoomE4.Rup660
