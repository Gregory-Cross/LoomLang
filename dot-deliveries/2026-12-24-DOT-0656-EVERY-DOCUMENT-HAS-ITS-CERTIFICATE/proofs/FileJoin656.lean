import LoomE4.Decode
import LoomE4.Total
namespace LoomE4.Reader656
open LoomE4.Decode

/-- Ordinary admitted reader boundary. It is not a completed run or an
    assertion about linked-exact selections, descriptor digests or records. -/
def AdmittedFile (bytes:ByteArray)(a:Start):Prop :=
  ∃ doc,documentOfBytes bytes=.ok doc ∧ doc.grounds=[] ∧ doc.start=.ok a

def FileRuns (bytes:ByteArray)(o:Outcome):Prop :=
  ∃ a,AdmittedFile bytes a ∧ Runs a.program a.schedule a.input a.allowance o

/-- The binding a file-level theorem needs: the actual admitted file has
    precisely these graph/input/schedule/allowance. The general certificate
    production theorem is *not* assumed to establish this. -/
def FileGraph (bytes:ByteArray)(P:Program)(σ:Schedule)(x:Value)(k:Pair):Prop :=
  ∃ a,AdmittedFile bytes a ∧ a.program=P ∧ a.schedule=σ ∧ a.input=x ∧ a.allowance=k

theorem admitted_unique {bytes:ByteArray}{a b:Start}
    (ha:AdmittedFile bytes a)(hb:AdmittedFile bytes b):a=b := by
  obtain ⟨d,hd,_,hs⟩:=ha
  obtain ⟨e,he,_,ht⟩:=hb
  have de:d=e:=Except.ok.inj (hd.symm.trans he)
  subst e
  exact Except.ok.inj (hs.symm.trans ht)

-- Outer byte boundary only: a graph theorem applies to the file exactly
-- when the admitted reader correspondence has been established.
theorem file_run_iff {bytes:ByteArray}{P:Program}{σ:Schedule}{x:Value}{k:Pair}
    (h:FileGraph bytes P σ x k)(o:Outcome):
    FileRuns bytes o ↔ Runs P σ x k o := by
  obtain ⟨a,ha,hp,hs,hx,hk⟩:=h
  constructor
  · rintro ⟨b,hb,hr⟩
    have eq: b=a:=admitted_unique hb ha
    subst b
    simpa only [hp,hs,hx,hk] using hr
  · intro hr
    exact ⟨a,ha,by simpa only [hp,hs,hx,hk] using hr⟩
#print axioms admitted_unique
#print axioms file_run_iff
end LoomE4.Reader656
