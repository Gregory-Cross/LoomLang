import Controls619
namespace LoomE4.SmallText619
set_option maxRecDepth 10000
set_option maxHeartbeats 20000000
private def rootDebit (o : Outcome) : Pair := match o.trace.find? (fun e=>decide (e.site=s "r")) with | some e=>⟨e.work,e.cons⟩ | none=>⟨0,0⟩
private def cause (o : Outcome) : String := match o.result with | .interrupted i _=>i.cause | _=>""
def p28:Source := ⟨"d",s "r",.input (s "a"),.input (s "b")⟩
def r28:Outcome := p28.text.run (none) 5 ⟨100,20⟩
theorem step_match28: runFor p28.program (none) 40 (start (.nat 5) ⟨100,20⟩)=some r28 := by rfl
theorem forecast28: total r28.trace=⟨41,4⟩ ∧ r28.trace.length=4 ∧ r28.bal=⟨59,16⟩ ∧ rootDebit r28=⟨38,4⟩ ∧
 code r28.result=11 := by decide +kernel
def p29:Source := ⟨"d",s "r",.input (s "a"),.input (s "b")⟩
def r29:Outcome := p29.text.run (none) 5 ⟨41,4⟩
theorem step_match29: runFor p29.program (none) 40 (start (.nat 5) ⟨41,4⟩)=some r29 := by rfl
theorem forecast29: total r29.trace=⟨41,4⟩ ∧ r29.trace.length=4 ∧ r29.bal=⟨0,0⟩ ∧ rootDebit r29=⟨38,4⟩ ∧
 code r29.result=11 := by decide +kernel
def p30:Source := ⟨"d",s "r",.input (s "a"),.input (s "b")⟩
def r30:Outcome := p30.text.run (none) 5 ⟨40,4⟩
theorem step_match30: runFor p30.program (none) 40 (start (.nat 5) ⟨40,4⟩)=some r30 := by rfl
theorem forecast30: total r30.trace=⟨3,0⟩ ∧ r30.trace.length=3 ∧ r30.bal=⟨37,4⟩ ∧ rootDebit r30=⟨0,0⟩ ∧
 cutCode r30.result=1 := by decide +kernel
def p31:Source := ⟨"d",s "r",.input (s "a"),.input (s "b")⟩
def r31:Outcome := p31.text.run (none) 5 ⟨41,3⟩
theorem step_match31: runFor p31.program (none) 40 (start (.nat 5) ⟨41,3⟩)=some r31 := by rfl
theorem forecast31: total r31.trace=⟨3,0⟩ ∧ r31.trace.length=3 ∧ r31.bal=⟨38,3⟩ ∧ rootDebit r31=⟨0,0⟩ ∧
 cutCode r31.result=2 := by decide +kernel
def p32:Source := ⟨"d",s "r",.input (s "a"),.input (s "b")⟩
def r32:Outcome := p32.text.run (none) 5 ⟨40,3⟩
theorem step_match32: runFor p32.program (none) 40 (start (.nat 5) ⟨40,3⟩)=some r32 := by rfl
theorem forecast32: total r32.trace=⟨3,0⟩ ∧ r32.trace.length=3 ∧ r32.bal=⟨37,3⟩ ∧ rootDebit r32=⟨0,0⟩ ∧
 cutCode r32.result=1 := by decide +kernel
def p33:Source := ⟨"d",s "r",.input (s "a"),.input (s "b")⟩
def r33:Outcome := p33.text.run (none) 5 ⟨0,20⟩
theorem step_match33: runFor p33.program (none) 40 (start (.nat 5) ⟨0,20⟩)=some r33 := by rfl
theorem forecast33: total r33.trace=⟨0,0⟩ ∧ r33.trace.length=0 ∧ r33.bal=⟨0,20⟩ ∧ rootDebit r33=⟨0,0⟩ ∧
 cutCode r33.result=1 := by decide +kernel
def p34:Source := ⟨"d",s "r",.input (s "a"),.input (s "b")⟩
def r34:Outcome := p34.text.run (none) 5 ⟨1,20⟩
theorem step_match34: runFor p34.program (none) 40 (start (.nat 5) ⟨1,20⟩)=some r34 := by rfl
theorem forecast34: total r34.trace=⟨1,0⟩ ∧ r34.trace.length=1 ∧ r34.bal=⟨0,20⟩ ∧ rootDebit r34=⟨0,0⟩ ∧
 cutCode r34.result=1 := by decide +kernel
def p35:Source := ⟨"d",s "r",.input (s "a"),.input (s "b")⟩
def r35:Outcome := p35.text.run (none) 5 ⟨2,20⟩
theorem step_match35: runFor p35.program (none) 40 (start (.nat 5) ⟨2,20⟩)=some r35 := by rfl
theorem forecast35: total r35.trace=⟨2,0⟩ ∧ r35.trace.length=2 ∧ r35.bal=⟨0,20⟩ ∧ rootDebit r35=⟨0,0⟩ ∧
 cutCode r35.result=1 := by decide +kernel
def p36:Source := ⟨"d",s "r",.input (s "a"),.input (s "b")⟩
def r36:Outcome := p36.text.run (some ⟨s "r",1,.beforeQuote,"test interruption"⟩) 5 ⟨100,20⟩
theorem step_match36: runFor p36.program (some ⟨s "r",1,.beforeQuote,"test interruption"⟩) 40 (start (.nat 5) ⟨100,20⟩)=some r36 := by rfl
theorem forecast36: total r36.trace=⟨3,0⟩ ∧ r36.trace.length=3 ∧ r36.bal=⟨97,20⟩ ∧ rootDebit r36=⟨0,0⟩ ∧
 cause r36="test interruption" := by decide +kernel
def p37:Source := ⟨"d",s "r",.input (s "a"),.input (s "b")⟩
def r37:Outcome := p37.text.run (some ⟨s "r",1,.hold,"test interruption"⟩) 5 ⟨100,20⟩
theorem step_match37: runFor p37.program (some ⟨s "r",1,.hold,"test interruption"⟩) 40 (start (.nat 5) ⟨100,20⟩)=some r37 := by rfl
theorem forecast37: total r37.trace=⟨3,0⟩ ∧ r37.trace.length=3 ∧ r37.bal=⟨97,20⟩ ∧ rootDebit r37=⟨0,0⟩ ∧
 cause r37="test interruption" := by decide +kernel
def p38:Source := ⟨"d",s "r",.input (s "a"),.input (s "b")⟩
def r38:Outcome := p38.text.run (some ⟨s "r",1,.commit,"test interruption"⟩) 5 ⟨100,20⟩
theorem step_match38: runFor p38.program (some ⟨s "r",1,.commit,"test interruption"⟩) 40 (start (.nat 5) ⟨100,20⟩)=some r38 := by rfl
theorem forecast38: total r38.trace=⟨41,4⟩ ∧ r38.trace.length=4 ∧ r38.bal=⟨59,16⟩ ∧ rootDebit r38=⟨38,4⟩ ∧
 cause r38="test interruption" := by decide +kernel
def p39:Source := ⟨"d",s "r",.input (s "a"),.input (s "b")⟩
def r39:Outcome := p39.text.run (some ⟨s "a",1,.beforeQuote,"test interruption"⟩) 5 ⟨100,20⟩
theorem step_match39: runFor p39.program (some ⟨s "a",1,.beforeQuote,"test interruption"⟩) 40 (start (.nat 5) ⟨100,20⟩)=some r39 := by rfl
theorem forecast39: total r39.trace=⟨1,0⟩ ∧ r39.trace.length=1 ∧ r39.bal=⟨99,20⟩ ∧ rootDebit r39=⟨0,0⟩ ∧
 cause r39="test interruption" := by decide +kernel
def p40:Source := ⟨"d",s "r",.input (s "a"),.input (s "b")⟩
def r40:Outcome := p40.text.run (some ⟨s "entry",1,.commit,"test interruption"⟩) 5 ⟨100,20⟩
theorem step_match40: runFor p40.program (some ⟨s "entry",1,.commit,"test interruption"⟩) 40 (start (.nat 5) ⟨100,20⟩)=some r40 := by rfl
theorem forecast40: total r40.trace=⟨1,0⟩ ∧ r40.trace.length=1 ∧ r40.bal=⟨99,20⟩ ∧ rootDebit r40=⟨0,0⟩ ∧
 cause r40="test interruption" := by decide +kernel
def p41:Source := ⟨"d",s "r",.input (s "a"),.input (s "b")⟩
def r41:Outcome := p41.text.run (some ⟨s "r",2,.commit,"test interruption"⟩) 5 ⟨100,20⟩
theorem step_match41: runFor p41.program (some ⟨s "r",2,.commit,"test interruption"⟩) 40 (start (.nat 5) ⟨100,20⟩)=some r41 := by rfl
theorem forecast41: total r41.trace=⟨41,4⟩ ∧ r41.trace.length=4 ∧ r41.bal=⟨59,16⟩ ∧ rootDebit r41=⟨38,4⟩ ∧
 code r41.result=11 := by decide +kernel
end LoomE4.SmallText619
