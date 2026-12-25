import OldBridge686
import Complete09Math674
namespace TrueClaims686
open BothEditions
open LoomE3.ShortestExist LoomE3.CertifiedWalk

def walkProgram : LoomE4.Program := OldBridge686.program LoomE3.ShortestShelf.program

theorem walk_plain686 : OldBridge686.Plain LoomE3.ShortestShelf.program := by
  have h : LoomE3.ShortestShelf.program.defs.all (fun d=>match d.body with | .plain _=>true | _=>false)=true := by decide +kernel
  intro d hd
  have hh:=List.all_eq_true.mp h d hd
  cases he:d.body with
  | plain e=>exact ⟨e,rfl⟩
  | ruled rs=>simp [he] at hh

theorem walk_true_e4 (G : List LoomE3.Edges.Edge) (n s t : Nat) (d : Int)
    (hs : 1≤s ∧ s≤n) (ht : 1≤t ∧ t≤n)
    (hg : G.all (LoomE3.Edges.Edge.good n)=true)
    (hmin : ∃ es, Walk (mapped G) s t es ∧ cost es=d ∧ ∀ fs, Walk (mapped G) s t fs → d≤cost fs) :
    ∃ q : LoomE3.ShortestShelf.Input, q.G=G ∧ q.n=n ∧ q.s=s ∧ q.t=t ∧
      q.S.length=n ∧ q.T.length=n ∧ q.P.length=n ∧ q.ids.length≤n-1 ∧
      ∃ p,LoomE4.Returns walkProgram (lift q.encode)
        (lift (LoomE3.ShortestShelf.finiteResult d.toNat (-d).toNat)) p := by
  obtain ⟨q,hG,hn,hs',ht',hS,hT,hP,hI,p,hp⟩:=trueFinite674 G n s t d hs ht hg hmin
  obtain ⟨o,ho,_,hret,_⟩:=hp p
  have hv:=LoomE3.value_of_run ho ((hret ⟨Nat.le_refl _,Nat.le_refl _⟩).1)
  have h4:=OldBridge686.old_value_lift walk_plain686 hv
  have h4' : walkProgram.value walkProgram.entry [lift q.encode] =
      some (lift (LoomE3.ShortestShelf.finiteResult d.toNat (-d).toNat)) := h4
  obtain ⟨p4,hp4⟩:=LoomE4.returns_of_value h4'
  exact ⟨q,hG,hn,hs',ht',hS,hT,hP,hI,p4,hp4⟩

#print axioms walk_true_e4
end TrueClaims686
