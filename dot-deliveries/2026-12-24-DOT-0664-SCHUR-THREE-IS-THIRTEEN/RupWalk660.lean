import RupScanValue660
import RupModel660
namespace LoomE4.Rup660
open RupGraph660 Refutation660
set_option maxRecDepth 100000
set_option maxHeartbeats 70000000
set_option linter.unusedSimpArgs false

theorem pair_get0 (p:Nat×Nat):(getEvent (pairV p) (.nat 0)).2=.nat p.1 := rfl
theorem pair_get1 (p:Nat×Nat):(getEvent (pairV p) (.nat 1)).2=.nat p.2 := rfl

theorem walk_value (cs:List (List Nat))(hs:List Nat)(cur fuel j m:Nat)
 (hc:cur≤cs.length)(hj:j+fuel=hs.length):
 program.value 4 [tableV cs,rowV hs,.nat j,.nat cur,.nat m]=some (.nat (walkCode cs hs cur fuel j m)) := by
 induction fuel generalizing j m with
 | zero=>
   rw [value_plain (d:=def_hintWalk) rfl rfl]
   simp [body_hintWalk,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,rowV,lengthEvent,walkCode,show j=hs.length by omega]
 | succ fuel ih=>
   rw [value_plain (d:=def_hintWalk) rfl rfl]
   have g:=get_row hs j (by omega)
   by_cases h:atN hs j<cur
   · have gg:=get_table cs (atN hs j) (by omega)
     let c:=atR cs (atN hs j)
     let p:=scanCode c c.length m 0 0
     have hv:=scan_value c c.length m 0 0 (by omega)
     have hn:=ih (j+1) (setBit m p.2) (by omega)
     have hn0:j<hs.length:=by omega
     by_cases h0:p.1=0 <;> by_cases h1:p.1=1 <;> by_cases hf:fuel=0 <;>
     dsimp [p,c] at hv hn h0 h1 <;>
     simp only [rowV,setBit] at g gg hv hn <;>
     have hLast:(j+1=hs.length)=(fuel=0):=propext (by constructor <;> intro h <;> omega) <;>
     have hMore:(j+1<hs.length)=(fuel≠0):=propext (by constructor <;> intro h <;> omega) <;>
     simp [body_hintWalk,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,rowV,lengthEvent,g,gg,hv,hn,pair_get0,pair_get1,walkCode,c,p,h,h0,h1,hf,hn0,hLast,hMore,setBit,eq_comm]
   · have hn0:j<hs.length:=by omega
     simp only [rowV] at g
     simp [body_hintWalk,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,rowV,lengthEvent,g,walkCode,h,hn0,eq_comm]
     intro hb; split at hb <;> omega

theorem step_value (cs hs:List (List Nat))(init fuel cur:Nat)
 (hc:init≤cur)(hm:cur+fuel≤cs.length)(hh:cur+fuel-init=hs.length):
 program.value 5 [tableV cs,tableV hs,.nat init,.nat cur,.nat (cur+fuel)]=some (.nat (stepCode cs hs init fuel cur)) := by
 induction fuel generalizing cur with
 | zero=>rw [value_plain (d:=def_steps) rfl rfl];simp [body_steps,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,stepCode]
 | succ fuel ih=>
   rw [value_plain (d:=def_steps) rfl rfl]
   let c:=atR cs cur
   let h:=atR hs (cur-init)
   have gc:=get_table cs cur (by omega)
   have gh:=get_table hs (cur-init) (by omega)
   have va:=assume_value c c.length 0 (by omega)
   have vw:=walk_value cs h cur h.length 0 (assumeCode c c.length 0) (by omega) (by omega)
   have vn:=ih (cur+1) (by omega) (by omega) (by omega)
   have he:cur+1+fuel=cur+(fuel+1):=by omega
   rw [he] at vn
   by_cases hp:walkCode cs h cur h.length 0 (assumeCode c c.length 0)=1 <;>
   dsimp [c,h] at va vw hp <;>
   simp only [rowV] at gc gh va vw <;>
   simp [body_steps,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,stepCode,gc,gh,va,vw,vn,rowV,lengthEvent,c,h,hp,show cur<cur+(fuel+1) by omega,eq_comm] <;> (intro hb; split at hb <;> omega)

def inputV (n init:Nat)(cs hs:List (List Nat)):Value:=.tuple [.nat n,.nat init,tableV cs,tableV hs]
theorem main_value (n init:Nat)(cs hs:List (List Nat)):
 program.value 6 [inputV n init cs hs]=some (.nat (mainCode n init cs hs)) := by
 rw [value_plain (d:=def_main) rfl rfl]
 by_cases hi:init<cs.length
 · have g:=get_table cs (cs.length-1) (by omega)
   have vt:=table_value cs n cs.length (by omega)
   by_cases hh:hs.length=cs.length-init
   · have vw:=step_value cs hs init (cs.length-init) init (by omega) (by omega) (by omega)
     have he:init+(cs.length-init)=cs.length:=by omega
     rw [he] at vw
     simp [rowV,tableV,getEvent] at g
     simp only [rowV,tableV] at vt vw
     by_cases he0:(atR cs (cs.length-1)).length=0 <;> by_cases ht:vTable cs n cs.length=1 <;>
     simp [body_main,inputV,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,getEvent,lengthEvent,rowV,tableV,mainCode,g,vt,vw,hi,hh,he0,ht,eq_comm] <;> (intro hb; split at hb <;> omega)
   · simp [body_main,inputV,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,getEvent,lengthEvent,rowV,tableV,mainCode,hi,hh,eq_comm]
     intro hb; split at hb <;> omega
 · simp [body_main,inputV,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,getEvent,lengthEvent,rowV,tableV,mainCode,hi,eq_comm]
   intro hb; split at hb <;> omega

#print axioms walk_value
#print axioms step_value
#print axioms main_value
end LoomE4.Rup660
