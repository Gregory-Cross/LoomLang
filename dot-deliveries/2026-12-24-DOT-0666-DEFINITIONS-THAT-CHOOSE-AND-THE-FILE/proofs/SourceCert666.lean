import FullDefinitions666
import ShelfData666
import ShelfPart661
import FileJoin656
namespace LoomE4.Shelf666
open LoomE4.Decode LoomE4.Shelf661 LoomE4.Document652 LoomE4.Reader656
set_option maxHeartbeats 5000000

-- Certificate of the exact source-fragment read. This fragment comparison
-- has its own prelude and is not the whole document reader.
def SourceCert666 (j:J):Prop :=
  ∃ s defs post, sourceFragment661 j=.ok s ∧ defsResult661 s=.ok (defs,post) ∧
    FullDefs666 s.cx s.st s.cx.defs defs post

def sourceOK666 (j:J):Bool :=
  match sourceFragment661 j with
  | .error _=>false
  | .ok s=>match defsResult661 s with
    | .error _=>false
    | .ok _=>true

theorem source_cert666 (j:J)(h:sourceOK666 j=true):SourceCert666 j:=by
  unfold sourceOK666 at h
  cases hs:sourceFragment661 j with
  | error msg=>simp [hs] at h
  | ok s=>
    cases hd:defsResult661 s with
    | error msg=>simp [hs,hd] at h
    | ok pair=>
      rcases pair with ⟨defs,post⟩
      exact ⟨s,defs,post,hs,hd,FullDefs666.complete hd⟩

-- The missing actual full document bridge is explicit. This statement
-- carries actual admitted bytes, source and all Start graph/run fields,
-- with the independent source-derived definition certificate.
theorem file_cert_conditional666
    (bytes:ByteArray)(j:J)(s:SourceFragment661)(defs:List Def)(post:St)(a:Start)
    (ha:AdmittedFile bytes a)
    (hsource:∃ text:String,text.toUTF8=bytes ∧ read text=.ok j)
    (hs:sourceFragment661 j=.ok s)(hd:defsResult661 s=.ok (defs,post))
    (hp:a.program=Program.mk [] defs s.e)(hx:a.input=s.input)(hk:a.allowance=s.grant)
    (hσ:a.schedule=none):
    ∃ p, AdmittedFile bytes a ∧ (∃ text:String,text.toUTF8=bytes ∧ read text=.ok j) ∧
      a.program=p ∧ a.input=s.input ∧ a.allowance=s.grant ∧ a.schedule=none ∧
      FullDefs666 s.cx s.st s.cx.defs p.defs post := by
  exact ⟨a.program,ha,hsource,rfl,hx,hk,hσ,by rw [hp]; exact FullDefs666.complete hd⟩

#print axioms source_cert666
#print axioms file_cert_conditional666
end LoomE4.Shelf666
