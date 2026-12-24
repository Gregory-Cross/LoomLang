import Controls619
namespace LoomE4.SmallText619
set_option maxRecDepth 10000
set_option maxHeartbeats 20000000
private def rootDebit (o : Outcome) : Pair := match o.trace.find? (fun e=>decide (e.site=s "r")) with | some e=>⟨e.work,e.cons⟩ | none=>⟨0,0⟩
private def cause (o : Outcome) : String := match o.result with | .interrupted i _=>i.cause | _=>""
def p14:Source := ⟨"d",s "r",.literal (s "a") 2,.input (s "b")⟩
def r14:Outcome := p14.text.run (none) 5 ⟨100,20⟩
theorem step_match14: runFor p14.program (none) 40 (start (.nat 5) ⟨100,20⟩)=some r14 := by rfl
theorem forecast14: total r14.trace=⟨36,3⟩ ∧ r14.trace.length=4 ∧ r14.bal=⟨64,17⟩ ∧ rootDebit r14=⟨33,3⟩ ∧
 code r14.result=8 := by decide +kernel
def p15:Source := ⟨"d",s "r",.literal (s "a") 2,.input (s "b")⟩
def r15:Outcome := p15.text.run (none) 5 ⟨36,3⟩
theorem step_match15: runFor p15.program (none) 40 (start (.nat 5) ⟨36,3⟩)=some r15 := by rfl
theorem forecast15: total r15.trace=⟨36,3⟩ ∧ r15.trace.length=4 ∧ r15.bal=⟨0,0⟩ ∧ rootDebit r15=⟨33,3⟩ ∧
 code r15.result=8 := by decide +kernel
def p16:Source := ⟨"d",s "r",.literal (s "a") 2,.input (s "b")⟩
def r16:Outcome := p16.text.run (none) 5 ⟨35,3⟩
theorem step_match16: runFor p16.program (none) 40 (start (.nat 5) ⟨35,3⟩)=some r16 := by rfl
theorem forecast16: total r16.trace=⟨3,0⟩ ∧ r16.trace.length=3 ∧ r16.bal=⟨32,3⟩ ∧ rootDebit r16=⟨0,0⟩ ∧
 cutCode r16.result=1 := by decide +kernel
def p17:Source := ⟨"d",s "r",.literal (s "a") 2,.input (s "b")⟩
def r17:Outcome := p17.text.run (none) 5 ⟨36,2⟩
theorem step_match17: runFor p17.program (none) 40 (start (.nat 5) ⟨36,2⟩)=some r17 := by rfl
theorem forecast17: total r17.trace=⟨3,0⟩ ∧ r17.trace.length=3 ∧ r17.bal=⟨33,2⟩ ∧ rootDebit r17=⟨0,0⟩ ∧
 cutCode r17.result=2 := by decide +kernel
def p18:Source := ⟨"d",s "r",.literal (s "a") 2,.input (s "b")⟩
def r18:Outcome := p18.text.run (none) 5 ⟨35,2⟩
theorem step_match18: runFor p18.program (none) 40 (start (.nat 5) ⟨35,2⟩)=some r18 := by rfl
theorem forecast18: total r18.trace=⟨3,0⟩ ∧ r18.trace.length=3 ∧ r18.bal=⟨32,2⟩ ∧ rootDebit r18=⟨0,0⟩ ∧
 cutCode r18.result=1 := by decide +kernel
def p19:Source := ⟨"d",s "r",.literal (s "a") 2,.input (s "b")⟩
def r19:Outcome := p19.text.run (none) 5 ⟨0,20⟩
theorem step_match19: runFor p19.program (none) 40 (start (.nat 5) ⟨0,20⟩)=some r19 := by rfl
theorem forecast19: total r19.trace=⟨0,0⟩ ∧ r19.trace.length=0 ∧ r19.bal=⟨0,20⟩ ∧ rootDebit r19=⟨0,0⟩ ∧
 cutCode r19.result=1 := by decide +kernel
def p20:Source := ⟨"d",s "r",.literal (s "a") 2,.input (s "b")⟩
def r20:Outcome := p20.text.run (none) 5 ⟨1,20⟩
theorem step_match20: runFor p20.program (none) 40 (start (.nat 5) ⟨1,20⟩)=some r20 := by rfl
theorem forecast20: total r20.trace=⟨1,0⟩ ∧ r20.trace.length=1 ∧ r20.bal=⟨0,20⟩ ∧ rootDebit r20=⟨0,0⟩ ∧
 cutCode r20.result=1 := by decide +kernel
def p21:Source := ⟨"d",s "r",.literal (s "a") 2,.input (s "b")⟩
def r21:Outcome := p21.text.run (none) 5 ⟨2,20⟩
theorem step_match21: runFor p21.program (none) 40 (start (.nat 5) ⟨2,20⟩)=some r21 := by rfl
theorem forecast21: total r21.trace=⟨2,0⟩ ∧ r21.trace.length=2 ∧ r21.bal=⟨0,20⟩ ∧ rootDebit r21=⟨0,0⟩ ∧
 cutCode r21.result=1 := by decide +kernel
def p22:Source := ⟨"d",s "r",.literal (s "a") 2,.input (s "b")⟩
def r22:Outcome := p22.text.run (some ⟨s "r",1,.beforeQuote,"test interruption"⟩) 5 ⟨100,20⟩
theorem step_match22: runFor p22.program (some ⟨s "r",1,.beforeQuote,"test interruption"⟩) 40 (start (.nat 5) ⟨100,20⟩)=some r22 := by rfl
theorem forecast22: total r22.trace=⟨3,0⟩ ∧ r22.trace.length=3 ∧ r22.bal=⟨97,20⟩ ∧ rootDebit r22=⟨0,0⟩ ∧
 cause r22="test interruption" := by decide +kernel
def p23:Source := ⟨"d",s "r",.literal (s "a") 2,.input (s "b")⟩
def r23:Outcome := p23.text.run (some ⟨s "r",1,.hold,"test interruption"⟩) 5 ⟨100,20⟩
theorem step_match23: runFor p23.program (some ⟨s "r",1,.hold,"test interruption"⟩) 40 (start (.nat 5) ⟨100,20⟩)=some r23 := by rfl
theorem forecast23: total r23.trace=⟨3,0⟩ ∧ r23.trace.length=3 ∧ r23.bal=⟨97,20⟩ ∧ rootDebit r23=⟨0,0⟩ ∧
 cause r23="test interruption" := by decide +kernel
def p24:Source := ⟨"d",s "r",.literal (s "a") 2,.input (s "b")⟩
def r24:Outcome := p24.text.run (some ⟨s "r",1,.commit,"test interruption"⟩) 5 ⟨100,20⟩
theorem step_match24: runFor p24.program (some ⟨s "r",1,.commit,"test interruption"⟩) 40 (start (.nat 5) ⟨100,20⟩)=some r24 := by rfl
theorem forecast24: total r24.trace=⟨36,3⟩ ∧ r24.trace.length=4 ∧ r24.bal=⟨64,17⟩ ∧ rootDebit r24=⟨33,3⟩ ∧
 cause r24="test interruption" := by decide +kernel
def p25:Source := ⟨"d",s "r",.literal (s "a") 2,.input (s "b")⟩
def r25:Outcome := p25.text.run (some ⟨s "a",1,.beforeQuote,"test interruption"⟩) 5 ⟨100,20⟩
theorem step_match25: runFor p25.program (some ⟨s "a",1,.beforeQuote,"test interruption"⟩) 40 (start (.nat 5) ⟨100,20⟩)=some r25 := by rfl
theorem forecast25: total r25.trace=⟨1,0⟩ ∧ r25.trace.length=1 ∧ r25.bal=⟨99,20⟩ ∧ rootDebit r25=⟨0,0⟩ ∧
 cause r25="test interruption" := by decide +kernel
def p26:Source := ⟨"d",s "r",.literal (s "a") 2,.input (s "b")⟩
def r26:Outcome := p26.text.run (some ⟨s "entry",1,.commit,"test interruption"⟩) 5 ⟨100,20⟩
theorem step_match26: runFor p26.program (some ⟨s "entry",1,.commit,"test interruption"⟩) 40 (start (.nat 5) ⟨100,20⟩)=some r26 := by rfl
theorem forecast26: total r26.trace=⟨1,0⟩ ∧ r26.trace.length=1 ∧ r26.bal=⟨99,20⟩ ∧ rootDebit r26=⟨0,0⟩ ∧
 cause r26="test interruption" := by decide +kernel
def p27:Source := ⟨"d",s "r",.literal (s "a") 2,.input (s "b")⟩
def r27:Outcome := p27.text.run (some ⟨s "r",2,.commit,"test interruption"⟩) 5 ⟨100,20⟩
theorem step_match27: runFor p27.program (some ⟨s "r",2,.commit,"test interruption"⟩) 40 (start (.nat 5) ⟨100,20⟩)=some r27 := by rfl
theorem forecast27: total r27.trace=⟨36,3⟩ ∧ r27.trace.length=4 ∧ r27.bal=⟨64,17⟩ ∧ rootDebit r27=⟨33,3⟩ ∧
 code r27.result=8 := by decide +kernel
end LoomE4.SmallText619
