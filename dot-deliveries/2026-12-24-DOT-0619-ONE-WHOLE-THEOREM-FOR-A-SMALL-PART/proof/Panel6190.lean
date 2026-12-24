import Controls619
namespace LoomE4.SmallText619
set_option maxRecDepth 10000
set_option maxHeartbeats 20000000
private def rootDebit (o : Outcome) : Pair := match o.trace.find? (fun e=>decide (e.site=s "r")) with | some e=>⟨e.work,e.cons⟩ | none=>⟨0,0⟩
private def cause (o : Outcome) : String := match o.result with | .interrupted i _=>i.cause | _=>""
def p00:Source := ⟨"d",s "r",.input (s "a"),.literal (s "b") 2⟩
def r00:Outcome := p00.text.run (none) 5 ⟨100,20⟩
theorem step_match00: runFor p00.program (none) 40 (start (.nat 5) ⟨100,20⟩)=some r00 := by rfl
theorem forecast00: total r00.trace=⟨36,3⟩ ∧ r00.trace.length=4 ∧ r00.bal=⟨64,17⟩ ∧ rootDebit r00=⟨33,3⟩ ∧
 code r00.result=8 := by decide +kernel
def p01:Source := ⟨"d",s "r",.input (s "a"),.literal (s "b") 2⟩
def r01:Outcome := p01.text.run (none) 5 ⟨36,3⟩
theorem step_match01: runFor p01.program (none) 40 (start (.nat 5) ⟨36,3⟩)=some r01 := by rfl
theorem forecast01: total r01.trace=⟨36,3⟩ ∧ r01.trace.length=4 ∧ r01.bal=⟨0,0⟩ ∧ rootDebit r01=⟨33,3⟩ ∧
 code r01.result=8 := by decide +kernel
def p02:Source := ⟨"d",s "r",.input (s "a"),.literal (s "b") 2⟩
def r02:Outcome := p02.text.run (none) 5 ⟨35,3⟩
theorem step_match02: runFor p02.program (none) 40 (start (.nat 5) ⟨35,3⟩)=some r02 := by rfl
theorem forecast02: total r02.trace=⟨3,0⟩ ∧ r02.trace.length=3 ∧ r02.bal=⟨32,3⟩ ∧ rootDebit r02=⟨0,0⟩ ∧
 cutCode r02.result=1 := by decide +kernel
def p03:Source := ⟨"d",s "r",.input (s "a"),.literal (s "b") 2⟩
def r03:Outcome := p03.text.run (none) 5 ⟨36,2⟩
theorem step_match03: runFor p03.program (none) 40 (start (.nat 5) ⟨36,2⟩)=some r03 := by rfl
theorem forecast03: total r03.trace=⟨3,0⟩ ∧ r03.trace.length=3 ∧ r03.bal=⟨33,2⟩ ∧ rootDebit r03=⟨0,0⟩ ∧
 cutCode r03.result=2 := by decide +kernel
def p04:Source := ⟨"d",s "r",.input (s "a"),.literal (s "b") 2⟩
def r04:Outcome := p04.text.run (none) 5 ⟨35,2⟩
theorem step_match04: runFor p04.program (none) 40 (start (.nat 5) ⟨35,2⟩)=some r04 := by rfl
theorem forecast04: total r04.trace=⟨3,0⟩ ∧ r04.trace.length=3 ∧ r04.bal=⟨32,2⟩ ∧ rootDebit r04=⟨0,0⟩ ∧
 cutCode r04.result=1 := by decide +kernel
def p05:Source := ⟨"d",s "r",.input (s "a"),.literal (s "b") 2⟩
def r05:Outcome := p05.text.run (none) 5 ⟨0,20⟩
theorem step_match05: runFor p05.program (none) 40 (start (.nat 5) ⟨0,20⟩)=some r05 := by rfl
theorem forecast05: total r05.trace=⟨0,0⟩ ∧ r05.trace.length=0 ∧ r05.bal=⟨0,20⟩ ∧ rootDebit r05=⟨0,0⟩ ∧
 cutCode r05.result=1 := by decide +kernel
def p06:Source := ⟨"d",s "r",.input (s "a"),.literal (s "b") 2⟩
def r06:Outcome := p06.text.run (none) 5 ⟨1,20⟩
theorem step_match06: runFor p06.program (none) 40 (start (.nat 5) ⟨1,20⟩)=some r06 := by rfl
theorem forecast06: total r06.trace=⟨1,0⟩ ∧ r06.trace.length=1 ∧ r06.bal=⟨0,20⟩ ∧ rootDebit r06=⟨0,0⟩ ∧
 cutCode r06.result=1 := by decide +kernel
def p07:Source := ⟨"d",s "r",.input (s "a"),.literal (s "b") 2⟩
def r07:Outcome := p07.text.run (none) 5 ⟨2,20⟩
theorem step_match07: runFor p07.program (none) 40 (start (.nat 5) ⟨2,20⟩)=some r07 := by rfl
theorem forecast07: total r07.trace=⟨2,0⟩ ∧ r07.trace.length=2 ∧ r07.bal=⟨0,20⟩ ∧ rootDebit r07=⟨0,0⟩ ∧
 cutCode r07.result=1 := by decide +kernel
def p08:Source := ⟨"d",s "r",.input (s "a"),.literal (s "b") 2⟩
def r08:Outcome := p08.text.run (some ⟨s "r",1,.beforeQuote,"test interruption"⟩) 5 ⟨100,20⟩
theorem step_match08: runFor p08.program (some ⟨s "r",1,.beforeQuote,"test interruption"⟩) 40 (start (.nat 5) ⟨100,20⟩)=some r08 := by rfl
theorem forecast08: total r08.trace=⟨3,0⟩ ∧ r08.trace.length=3 ∧ r08.bal=⟨97,20⟩ ∧ rootDebit r08=⟨0,0⟩ ∧
 cause r08="test interruption" := by decide +kernel
def p09:Source := ⟨"d",s "r",.input (s "a"),.literal (s "b") 2⟩
def r09:Outcome := p09.text.run (some ⟨s "r",1,.hold,"test interruption"⟩) 5 ⟨100,20⟩
theorem step_match09: runFor p09.program (some ⟨s "r",1,.hold,"test interruption"⟩) 40 (start (.nat 5) ⟨100,20⟩)=some r09 := by rfl
theorem forecast09: total r09.trace=⟨3,0⟩ ∧ r09.trace.length=3 ∧ r09.bal=⟨97,20⟩ ∧ rootDebit r09=⟨0,0⟩ ∧
 cause r09="test interruption" := by decide +kernel
def p10:Source := ⟨"d",s "r",.input (s "a"),.literal (s "b") 2⟩
def r10:Outcome := p10.text.run (some ⟨s "r",1,.commit,"test interruption"⟩) 5 ⟨100,20⟩
theorem step_match10: runFor p10.program (some ⟨s "r",1,.commit,"test interruption"⟩) 40 (start (.nat 5) ⟨100,20⟩)=some r10 := by rfl
theorem forecast10: total r10.trace=⟨36,3⟩ ∧ r10.trace.length=4 ∧ r10.bal=⟨64,17⟩ ∧ rootDebit r10=⟨33,3⟩ ∧
 cause r10="test interruption" := by decide +kernel
def p11:Source := ⟨"d",s "r",.input (s "a"),.literal (s "b") 2⟩
def r11:Outcome := p11.text.run (some ⟨s "a",1,.beforeQuote,"test interruption"⟩) 5 ⟨100,20⟩
theorem step_match11: runFor p11.program (some ⟨s "a",1,.beforeQuote,"test interruption"⟩) 40 (start (.nat 5) ⟨100,20⟩)=some r11 := by rfl
theorem forecast11: total r11.trace=⟨1,0⟩ ∧ r11.trace.length=1 ∧ r11.bal=⟨99,20⟩ ∧ rootDebit r11=⟨0,0⟩ ∧
 cause r11="test interruption" := by decide +kernel
def p12:Source := ⟨"d",s "r",.input (s "a"),.literal (s "b") 2⟩
def r12:Outcome := p12.text.run (some ⟨s "entry",1,.commit,"test interruption"⟩) 5 ⟨100,20⟩
theorem step_match12: runFor p12.program (some ⟨s "entry",1,.commit,"test interruption"⟩) 40 (start (.nat 5) ⟨100,20⟩)=some r12 := by rfl
theorem forecast12: total r12.trace=⟨1,0⟩ ∧ r12.trace.length=1 ∧ r12.bal=⟨99,20⟩ ∧ rootDebit r12=⟨0,0⟩ ∧
 cause r12="test interruption" := by decide +kernel
def p13:Source := ⟨"d",s "r",.input (s "a"),.literal (s "b") 2⟩
def r13:Outcome := p13.text.run (some ⟨s "r",2,.commit,"test interruption"⟩) 5 ⟨100,20⟩
theorem step_match13: runFor p13.program (some ⟨s "r",2,.commit,"test interruption"⟩) 40 (start (.nat 5) ⟨100,20⟩)=some r13 := by rfl
theorem forecast13: total r13.trace=⟨36,3⟩ ∧ r13.trace.length=4 ∧ r13.bal=⟨64,17⟩ ∧ rootDebit r13=⟨33,3⟩ ∧
 code r13.result=8 := by decide +kernel
end LoomE4.SmallText619
