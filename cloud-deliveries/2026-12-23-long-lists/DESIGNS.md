# 4 and 5 · Designs, and what a price may ask

PROPOSED, all of it, unless a line says otherwise. bits, h, j, s are those of edition 3. Prices are work / construction. "A flat tuple" is one whose members lie side by side in a build.

## The designs

### A · Join and cut

- *Meaning.* join(⟨x₀…x_{j−1}⟩, ⟨y₀…y_{k−1}⟩) = ⟨x₀…x_{j−1}, y₀…y_{k−1}⟩. cut(t, a, n) = ⟨t_a … t_{a+n−1}⟩, and none if a+n > j. join is associative with unit ⟨⟩, and join(cut(t,0,a), cut(t,a,j−a)) = t.
- *Price.* join: 3 + j + k / 1 + j + k. cut: h(t)+h(a)+h(n)+1+n / 1 + n. It copies slots and passes no digit of a member, so no s, as in get. This matches the proposed pages for bytes (`CONCAT.md`, DESIGN 1967).
- *Record.* The two sources and the length; not the slots.
- *Compiled program.* A copy. No difficulty.
- *Good for.* Building by halves (n log n), merging. *Bad for.* Adding members one at a time, n², and any table that changes: a put by two cuts and two joins costs about 3j. A cheaper price would need trees with sizes in their nodes, and then `get` at 2 + bits(i) is no longer honest: the way to position 0 would grow with j.

### B · A tuple with one member put (`put`)

- *Meaning.* The new value t[i:=v], for i = j one member more. *Price.* 4·bits(i) + h(v) + 5 / 1 + 3·bits(i+1), whoever holds t. *Record.* base, index, member, new name: a line of constant size but for open frames. *Compiled program.* A tree or anything as good; it may write in place when it is alone, but may not copy j members when it isn't.
- Page: [PUT.md](PUT.md).

### C · A builder, used once and then closed

- *Meaning.* A value b of a use-once sort. open() has no member, add(b, v) uses b up and gives the next one, close(b) uses it up and gives the tuple. So close(add(…add(open(), v₀)…, v_{n−1})) = ⟨v₀, …, v_{n−1}⟩.
- *Price.* open 1/1, add 2 + h(v) / 2, close 1/0. Two cells for one member pay for doubling the room: never more than 2n+1 for n members.
- *Record.* add names b and v. A name of a used-up b must be marked as such.
- *Compiled program.* A buffer that grows. No sharing can arise, so no question who else holds it.
- *What it needs.* The use-once check of DESIGN §1 for parameters, lets, branches, tuples and cases that hold a builder. Edition 3 has nothing of it; without the check, a second add to one b has no honest price. That is a far larger change than the other designs. And it only builds. Reading in between and changing need a use-once *table* besides, which can't be kept in two versions.
- *Without the check:* `gather(l)`, which makes a tuple of n members from a list of n cells, at 1 + 2n / 1 + n (the member and the rest of each cell). A list is a builder that anybody may hold. This is the cheapest design of all and needs no new idea, but it fixes the form of a list in the language.

### D · A table with keys

- *Meaning.* A finite function from naturals to values: put(m,k,v), get(m,k), drop(m,k), keys in rising order.
- *Price.* For a search tree over n keys of at most b digits: bits(n) comparisons, each at least 2b steps, and bits(n) new nodes of 4 cells. The price depends on n and on the shape, so either the shape (balancing rule) becomes a part of the language, or the price is an upper bound that no build may use as its own count.
- With naturals as keys one can also go down by the digits of the key: 2b steps / 3b cells, whatever n is. That price needs no shape.
- *Compiled program.* Must follow the bound for every order of keys.
- With `put` a program can have this itself: sorted keys that are fixed in advance, then positions. Without fixed keys, the shelf's tree does it.

### E · A loop that forms a tuple member by member

- *Meaning.* form(n, x ↦ e) = ⟨e(0), …, e(n−1)⟩, evaluated in this order; with a value carried along, form(n, a, (x,a) ↦ ⟨v, a′⟩).
- *Price.* 1 for each turn and the price of its body, at the end 1 + Σh(v_x) + n / 1 + n, as for a written tuple.
- *Order.* The bound first. Members made before a refusal stay paid, the tuple is never made.
- *Record.* A line for each turn. The open frame must not list the members made so far, as the frame of a written tuple does: that alone would make the record n².
- *Compiled program.* n slots, filled in order; nobody can hold the unfinished tuple, because the body can't name it. This is as good as a builder without the use-once check.
- *What it needs.* A binder form in the reader, two new variables, a turn (contract, B13 and LOOP.md have an unpriced one), and the rule for failure inside. It builds in 1 + n cells what `put` builds in about 3n·bits(n), but can change nothing.

## The four programs under each design

INFERENCE, growth only. The columns for edition 3 and `put` were measured ([REPORT.md](REPORT.md)).

| | edition 3 | A join, cut | B put | C builder | D keys | E form |
|---|---|---|---|---|---|---|
| build 1..n, add up | n | n log n | n log n | n | n log n | n |
| reverse | n | n log n | n log n | n | n log n | n |
| n changes and n reads | n log n, large factor | n² | n log n | n² | n log n | n², or n log n in batches |
| sort | n log n compares | same | same | same | same | same |

"n" leaves out the digits of the numbers. Only the third row hurts in edition 3, and only B and D help it.

## 5 · The hard point

A *build* is a way to carry out runs. Take two programs that both make n puts of members to tuples of n members:

- ALONE puts always into the newest tuple and lets the old one go.
- HELD puts always into the first tuple and holds it to the end.

`work/holders.py` has both. SOURCE (run): at n = 256 the reference charges both the same, 8712 work and 5662 construction for the 256 puts.

**Rule 1: copy always, 1 + j cells.** Honest for every build that copies. Unfair to ALONE by the factor j: n² is charged for what a build that reuses memory does in n steps.

**Rule 2: one step, always.** Unfair to HELD by the factor j for that build: it must copy and nobody paid. n puts at 1 cell each would then produce n tuples of n cells.

**Rule 3: count the holders in the reference run.** Edition 3 fixes when every holder lets go, so "is t held elsewhere?" has one answer that no build can change. The price would be exact for the flat build with reuse, if that build lets go at the same moments. But:

- ~~~
  A:  put(t, 0, 1)
  B:  let old = t in put(t, 0, 1)
  ~~~
  have the same value, and `old` is never read. A costs 1, B costs 1 + j. The free step `let` decides over a factor j.
- The same happens if a caller keeps a parameter that it won't read again, or if a tuple is put into a second place for a moment.
- The price is then no function of the operands. Then the Lean text (`Op.event` takes operands and gives the quote) and every page of prices has to speak of the store.
- A build that lets go earlier than the reference must still charge the copy that it doesn't make; one that shares constants differently must still count as the reference does.

So it breaks no build, but it is unfair between programs.

**Rule 4: allow only one holder (use-once).** Fair where it applies. HELD is refused before entry. That moves the unfairness from the price to the admission: a program that wants two versions must copy by hand, at j each.

**Rule 5: the price of the tree, about 3·bits(i+1) cells.** For the build that keeps tuples as trees this is exact for ALONE and for HELD: cells paid = cells made (SOURCE: `work/honest.py`, 300 random histories of 400 steps, half of them from an old version, worst ratio 1.0 for cells and 0.8 for steps). For the flat build it is unfair to ALONE, but only by the factor of the digits.

INFERENCE · **No rule that asks only for the operands is fair to the flat build.** Let such a rule charge π for a put into a tuple of j members. The flat build makes 1 cell in ALONE and 1 + j in HELD, and the operands are the same. So π is off by at least √(j+1) in one of the two, whatever π is. A rule can only be fair to a build that does nearly the same in both. Rule 5 picks such a build, and what remains is measured:

| n | cells, flat build alone | flat build, held | tree, both | paid, both |
|---|---|---|---|---|
| 16 | 16 | 272 | 178 | 178 |
| 256 | 256 | 65,792 | 5,662 | 5,662 |
| 4,096 | 4,096 | 16,781,312 | 139,306 | 139,306 |
| 65,536 | 65,536 | 4,295,032,832 | 3,014,710 | 3,014,710 |

So the answer to "find a rule, or show that every rule is unfair somewhere" is both: rule 5 never depends on the build and never charges too little, and it overcharges the lucky case by 11 to 46 cells for one at these sizes. That is the price of a price that asks nobody who else is holding the tuple.

NOT CHECKED, from memory: tables that keep all old versions and do better than a logarithm are known for machines with large words, at about the logarithm of the logarithm. They would make the overcharge smaller, not remove it, and nobody would want them in a price list.

**One more thing that the price doesn't say.** A flat tuple whose branches are reused by a tree stays in store as a whole. A run that holds one new tuple can so keep members alive in the build that the reference has let go. PUT.md, X1-g, names the two ways out.
