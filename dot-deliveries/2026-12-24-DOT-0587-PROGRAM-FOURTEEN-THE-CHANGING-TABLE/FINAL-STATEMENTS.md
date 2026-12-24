# Final actual declarations (Lean statements only)

All declarations below checked in compact source proof modules. Exact definitions as in STATEMENT.md and the named file source. Pure math no Loom dependency; body-Compute prices exclude incoming call and obtaining arguments, top entry and other phases.

## TableMath

~~~lean
theorem read_same (hf:Full d t) (hk:k.length=d) (h:change t k v=some u) :
    read u k=some v
~~~

~~~lean
theorem read_other (hf:Full d t) (hk:k.length=d) (hj:j.length=d)
    (h:change t k v=some u) (hne:j≠k) : read u j=read t j
~~~

~~~lean
theorem change_read (hf:Full d t) (hk:k.length=d) (hj:j.length=d)
    (h:change t k v=some u) :
    read u j = if j=k then some v else read t j
~~~

~~~lean
theorem read_zeros (d:Nat) (v:α) (k:Key) (hk:k.length=d) : read (zeros d v) k=some v
~~~

~~~lean
theorem functional_update (hf:Full d t) (hk:k.length=d) (h:change t k v=some u) :
    ∀ j, j.length=d → read u j = update (read t) k v j
~~~

## TableHistory

~~~lean
theorem written_history {t:Tree α} (hf:Full d t) (xs:List (Key×α))
    (hx:∀ kv∈xs,kv.1.length=d) :
    ∃ u,writeAll t xs=some u ∧ Full d u ∧
      ∀ j:Key, j.length=d → read u j=lastValue (read t j) j xs
~~~

~~~lean
theorem zero_history (d:Nat) (init:α) (xs:List (Key×α)) (hx:∀ kv∈xs,kv.1.length=d) :
    ∃ u,writeAll (zeros d init) xs=some u ∧ Full d u ∧
      ∀ j:Key,j.length=d → read u j=lastValue (some init) j xs
~~~

~~~lean
theorem readSum_history (t:Tree Nat) (ks:List Key) (acc:Nat)
    (f:Key→Nat) (hf:∀ j∈ks,read t j=some (f j)) :
    readSum t ks acc=some (acc+(ks.map f).sum)
~~~

~~~lean
theorem rank_lt (k:Key) : rank k < 4^k.length
~~~

~~~lean
theorem rank_injective_fixed (k j:Key) (hlen:k.length=j.length) (he:rank k=rank j) : k=j
~~~

## Raw2

~~~lean
theorem read_raw (t k : Value) : program.value 4 [t,k] = rawRead t k
~~~

~~~lean
theorem change_raw (t k v : Value) : program.value 5 [t,k,v] = rawChange t k v
~~~

## WholeRaw2

~~~lean
theorem writes_raw (t ls : Value) : program.value 2 [t,ls]=rawWrites t ls
~~~

~~~lean
theorem reads_raw (t ls a : Value) : program.value 3 [t,ls,a]=rawReads t a ls
~~~

~~~lean
theorem main_raw (x : Value) : program.value 0 [x]=rawMain x
~~~

~~~lean
theorem ordinaryReturned {x v σ k o} (h : Runs program σ x k o) (hr : o.result=.returned v) :
    rawMain x=some v
~~~

~~~lean
theorem returned_iff (x v : Value) :
    rawMain x=some v ↔ ∃ p, Returns program x v p ∧ ∀ q,Returns program x v q → q=p
~~~

## TablePrice

~~~lean
theorem read_rule (t:Table14.Tree Value) (k:Table14.Key) (v:Value)
    (hr:Table14.read t k=some v) :
    RuleBody body_read [encTree t,encWay k] v (readPrice k)
~~~

~~~lean
theorem change_rule (t:Table14.Tree Value) (k:Table14.Key) (v:Value) (u:Table14.Tree Value)
    (hr:Table14.change t k v=some u) :
    RuleBody body_change [encTree t,encWay k,v] (encTree u) (changePrice k v)
~~~

~~~lean
theorem writes_rule (t:Table14.Tree Value) (xs:List (Table14.Key × Value)) (u:Table14.Tree Value)
    (hr:Table14.writeAll t xs=some u) :
    RuleBody body_writes [encTree t,encChanges xs] (encTree u) (writesPrice xs)
~~~

~~~lean
theorem writes_price_fixed (d:Nat) (xs:List (Table14.Key×Value))
    (hx:∀ kv∈xs,kv.1.length=d) :
    writesPrice xs = ⟨xs.length*(34*d+22)+1+(xs.map fun kv=>kv.2.h).sum,xs.length*(5*d+2)⟩
~~~

## TableBulk

~~~lean
theorem reads_rule (t:Table14.Tree Value) (ks:List Table14.Key) (acc:Nat)
    (f:Table14.Key→Nat) (hf:∀ k∈ks,Table14.read t k=some (.nat (f k))) :
    RuleBody body_reads [encTree t,encPlaces ks,.nat acc] (.nat (acc+(ks.map f).sum)) (readsPrice f ks acc)
~~~

~~~lean
theorem zeros_body (d:Nat) (t:Table14.Tree Value) :
    Computes program [.nat d,encTree t] body_zeros (encTree (grow d t)) (zerosPrice d)
~~~

~~~lean
theorem grow_leaf (d:Nat) (v:Value) : grow d (.leaf v)=Table14.zeros d v
~~~

## Typed

~~~lean
theorem typedReturns (d:Nat) (xs:List (Key×Nat)) (ks:List Key)
    (hx:∀ kv∈xs,kv.1.length=d) (hk:∀ j∈ks,j.length=d) :
    Returns program (input d xs ks) (.nat ((ks.map fun j=>lastNat 0 j xs).sum)) (totalPrice d xs ks)
~~~

~~~lean
theorem typedAnyReturn {d xs ks σ k o v}
    (hx:∀ kv∈xs,kv.1.length=d) (hk:∀ j∈ks,j.length=d)
    (h:Runs program σ (input d xs ks) k o) (hr:o.result=.returned v) :
    v = .nat ((ks.map fun j=>lastNat 0 j xs).sum) ∧ totalPrice d xs ks ≤ k ∧ total o.trace=totalPrice d xs ks
~~~

~~~lean
theorem read_price_bound (k:Key) : (readPrice k).W ≤ 1+8*k.length
~~~

## General

~~~lean
theorem tableUpdate {t u : Tree Value} {d : Nat} {k : Key} {v : Value}
    (hf:Full d t) (hk:k.length=d) (hh:Table14.change t k v=some u) :
    ∀ j, j.length=d → Table14.read u j =
      if j=k then some v else Table14.read t j
~~~

~~~lean
theorem writes_bound (d b : Nat) (xs : List (Key×Value))
    (hd : ∀ kv∈xs,kv.1.length=d) (hv:∀ kv∈xs,kv.2.h≤b) :
    (writesPrice xs).W≤xs.length*(34*d+22+b)+1 ∧ (writesPrice xs).C=xs.length*(5*d+2)
~~~

Final exact top price: totalPrice d xs ks = ⟨22,0⟩ + zerosPrice d + writesPrice (valChanges xs) + readsPrice (fun j => lastNat 0 j xs) ks 0. valChanges maps each Nat payload to Value.nat; input = tuple [nat d, encChanges (valChanges xs), encPlaces ks]. lastNat folds writes in listed order, replacing init iff j matches current key; f(j)=lastNat 0 j xs.

Page sentence: On a table of depth d, a successful change at a d-digit base-four key sets the value read at that key and leaves the values read at every other d-digit key unchanged.

## Additional exact canonical-tree correspondence (kernel checked after statement reader)

~~~lean
theorem read_typed (t : Tree Value) (k : Key) :
    program.value 4 [encTree t,encWay k] = Table14.read t k
theorem change_typed (t : Tree Value) (k : Key) (v : Value) :
    program.value 5 [encTree t,encWay k,v] = (Table14.change t k v).map encTree
~~~

These cover even non-full pure trees and mismatching encoded key lengths, returning Option none where the pure partial operation fails. They do not replace the raw Value theorem. The optional page patch explicitly says “full four-way table” in response to the independent reader's qualification.
