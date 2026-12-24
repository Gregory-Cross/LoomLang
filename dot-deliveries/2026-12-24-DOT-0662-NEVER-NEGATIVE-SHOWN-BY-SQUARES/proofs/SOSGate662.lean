import SOSValue662
namespace LoomE4.SOS662
open _root_.SOS662
set_option maxRecDepth 80000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false

theorem gateNat (x:Nat):program.value 0 [.nat x]=some yes:=by
 rw [f_nat];simp [natBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,yes,tv]

def gate (a b:Option Value):Option Value:=a.bind fun v=> match v with
 | .case c j _=> if c=truth then if 1=j then b else some no else some .none
 | _=>some .none
theorem gate_tail {a b:Option Value}(h:gate a b=some yes):b=some yes:=by
 cases a with
 | none=>simp [gate] at h
 | some v=>
   cases v with
   | nat n=>simp [gate,yes,tv,Value.none,option,truth] at h
   | tuple vs=>simp [gate,yes,tv,Value.none,option,truth] at h
   | case c j v=>
     by_cases hc:c=truth
     · by_cases hj:1=j
       · simpa [gate,hc,hj] using h
       · simp [gate,hc,hj,no,yes,tv] at h
     · have hcc : c≠⟨"truth",2⟩:=hc
       simp [gate,hcc,yes,tv,Value.none,option,truth] at h

theorem gate_tv (b:Bool)(tail:Option Value):gate (some (tv b)) tail=if b then tail else some no:=by cases b <;> rfl
theorem gate_tv_yes {b:Bool}{tail:Option Value}(h:gate (some (tv b)) tail=some yes):b=true:=by
 cases b
 · simp [gate,no,yes,tv] at h
 · rfl

theorem gate_finish (a b:Option Value):
  gate (gate a b) (some yes)=gate a (gate b (some yes)):=by
 cases a with
 | none=>rfl
 | some v=>
   cases v with
   | nat n=>rfl
   | tuple vs=>rfl
   | case c j v=>
     by_cases hc:c=truth
     · by_cases hj:1=j <;> simp [gate,hc,hj,no,yes,tv]
     · have hcc : c≠⟨"truth",2⟩:=hc
       simp [gate,hcc,Value.none,option,truth]
theorem gate_yes (b:Option Value):gate (some yes) b=b:=by rfl

def input (n D:Nat)(P:Poly)(W:Squares)(K:List Exp):Value:=.tuple [.nat n,.nat D,polyV P,weightsV W,keysV K]
theorem main_gate (n D:Nat)(P:Poly)(W:Squares)(K:List Exp)(hD:0<D):
 program.value 23 [input n D P W K]=
 gate (program.value 6 [.nat n,polyV P,.nat 0])
 (gate (program.value 7 [.nat n,weightsV W,.nat 0])
 (gate (program.value 8 [.nat n,keysV K,.nat 0])
 (gate (program.value 10 [.nat n,polyV P,keysV K,.nat 0])
 (gate (program.value 14 [.nat n,weightsV W,keysV K,.nat 0])
 (gate (program.value 22 [.nat n,polyV P,weightsV W,keysV K,.nat 0]) (some yes)))))):=by
 rw [f_main]
 let t := gate (program.value 6 [.nat n,polyV P,.nat 0])
     (gate (program.value 7 [.nat n,weightsV W,.nat 0])
     (gate (program.value 8 [.nat n,keysV K,.nat 0])
     (gate (program.value 10 [.nat n,polyV P,keysV K,.nat 0])
     (gate (program.value 14 [.nat n,weightsV W,keysV K,.nat 0])
     (gate (program.value 22 [.nat n,polyV P,weightsV W,keysV K,.nat 0]) (some yes))))))
 have ht:ev program.value [input n D P W K] mainBody=gate t (some yes):=by
   simp [t,mainBody,input,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,gate,no,yes,getEvent,lengthEvent,gateNat,hD]
   repeat' first | rfl | (funext x; cases x <;> try rfl) | (split <;> simp_all) | congr 1
 rw [ht]
 simp only [t,gate_finish,gate_yes]

theorem main_zero_no (n:Nat)(P:Poly)(W:Squares)(K:List Exp):
 program.value 23 [input n 0 P W K]=some no:=by
 rw [f_main]
 simp [mainBody,input,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,gate,no,yes,getEvent,lengthEvent,gateNat]

theorem main_positive (n D:Nat)(P:Poly)(W:Squares)(K:List Exp)
 (h:program.value 23 [input n D P W K]=some yes):0<D:=by
 by_cases hd:D=0
 · subst D; rw [main_zero_no] at h; simp [no,yes,tv] at h
 · omega
#print axioms gate_tail
#print axioms gate_tv_yes
#print axioms gate_finish
#print axioms main_gate
#print axioms main_zero_no
#print axioms main_positive
end LoomE4.SOS662
