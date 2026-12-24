import Carried.Table.TableMath
namespace Table14

def writeAll (t:Tree α) : List (Key × α) → Option (Tree α)
  | [] => some t
  | (k,v)::xs => (change t k v).bind fun u => writeAll u xs

def lastValue (initial : Option α) (j:Key) : List (Key × α) → Option α
  | [] => initial
  | (k,v)::xs => lastValue (if j=k then some v else initial) j xs

theorem written_history {t:Tree α} (hf:Full d t) (xs:List (Key×α))
    (hx:∀ kv∈xs,kv.1.length=d) :
    ∃ u,writeAll t xs=some u ∧ Full d u ∧
      ∀ j:Key, j.length=d → read u j=lastValue (read t j) j xs := by
  induction xs generalizing t with
  | nil=>exact ⟨t,rfl,hf,fun _ _=>rfl⟩
  | cons kv xs ih=>
    rcases kv with ⟨k,v⟩
    have hk:k.length=d:=hx (k,v) (by simp)
    obtain ⟨w,hw,hfw⟩:=change_full hf hk v
    obtain ⟨u,hu,hfu,hist⟩:=ih hfw (fun kv hm=>hx kv (List.mem_cons_of_mem _ hm))
    refine ⟨u,?_,hfu,?_⟩
    · simp [writeAll,hw,hu]
    · intro j hj
      rw [hist j hj,lastValue,change_read hf hk hj hw]
theorem zero_history (d:Nat) (init:α) (xs:List (Key×α)) (hx:∀ kv∈xs,kv.1.length=d) :
    ∃ u,writeAll (zeros d init) xs=some u ∧ Full d u ∧
      ∀ j:Key,j.length=d → read u j=lastValue (some init) j xs := by
  obtain ⟨u,hu,hf,hist⟩:=written_history (zeros_full d init) xs hx
  exact ⟨u,hu,hf,fun j hj=>by rw [hist j hj,read_zeros d init j hj]⟩

def readSum (t:Tree Nat) : List Key → Nat → Option Nat
  | [], acc => some acc
  | k::ks, acc => (read t k).bind fun v => readSum t ks (acc+v)

theorem readSum_history (t:Tree Nat) (ks:List Key) (acc:Nat)
    (f:Key→Nat) (hf:∀ j∈ks,read t j=some (f j)) :
    readSum t ks acc=some (acc+(ks.map f).sum) := by
  induction ks generalizing acc with
  | nil=>simp [readSum]
  | cons k ks ih=>
    have hk:=hf k (by simp)
    rw [readSum,hk]
    simp only [Option.bind_some,List.map_cons,List.sum_cons]
    rw [ih _ (fun j hm=>hf j (List.mem_cons_of_mem _ hm))]
    simp [Nat.add_assoc]

-- Numeric form of big-endian base-four addresses: leading zeroes matter only
-- across different depths; at each fixed depth the rank map is injective.
def rank : Key → Nat
  | [] => 0
  | i::is => i.val * 4^is.length + rank is

theorem rank_lt (k:Key) : rank k < 4^k.length := by
  induction k with
  | nil=>decide
  | cons i is ih=>
    simp only [rank,List.length_cons,Nat.pow_succ]
    rcases digits i with rfl|rfl|rfl|rfl <;>
      simp only [Fin.val_zero,Fin.val_one,show (2:Fin 4).val=2 by decide,show (3:Fin 4).val=3 by decide] <;> omega

theorem rank_injective_fixed (k j:Key) (hlen:k.length=j.length) (he:rank k=rank j) : k=j := by
  induction k generalizing j with
  | nil=>cases j <;> simp_all
  | cons i is ih=>
    cases j with
    | nil=>simp at hlen
    | cons n ns =>
      have hh:is.length=ns.length:=by simpa using hlen
      have h1:=rank_lt is
      have h2:=rank_lt ns
      rw [←hh] at h2
      simp only [rank,←hh] at he
      have hd:i=n ∧ rank is=rank ns := by
        rcases digits i with rfl|rfl|rfl|rfl <;> rcases digits n with rfl|rfl|rfl|rfl <;>
          simp only [Fin.val_zero,Fin.val_one,show (2:Fin 4).val=2 by decide,show (3:Fin 4).val=3 by decide] at he <;>
          first | exact ⟨rfl,by omega⟩ | omega
      rw [hd.1,ih ns hh hd.2]

end Table14
