# Three forms, five lines each (PROPOSED except current E3 self call)

## A — current E3 self tail-call
1. Bind seed/arguments once; paid call after ordered argument producers, (1,0); ordinary entry separately1/0.
2. Every test, local read and step is E3; choose continuation structurally. If continuing, evaluate all next arguments before quoting self-call (1,0).
3. Old bindings stay live while obtaining next values; after paid call and no immediate stop, transfer ordered owners, replace activation, do not increase eligible self-tail depth.
4. A child/refused call stops with existing paid prefix; an after-call-commit interruption preserves payment and does not run next body. A false test returns state, no call fee.
5. Record actual case selection, argument producers/quote, Commit and next activation; no extra self-jump marker, and distinguish original creator from latest failure incoming call.

## B — counted carry, per DESIGN §15.4 with numerical proposal
1. “for i<n from s=seed do e”: n evaluated once then seed once, outside both binders; natural n fixed; wrong-kind n still obtains seed, then the loop gives none with no event and no price (DESIGN §16.6 Q-ForNone; docs/spec/evaluator/LOOP.md L02).
2. At each i ascending0..n−1, quote/commit (1+bits(i),bits(i)), constructs logical index digits and control work; bind fresh i and carried s. This is the trial price WD of docs/spec/evaluator/TURN.md, not a new one. The test i<n and the step of the private counter are free control work, bounded in LOOP.md L04 (C1).
3. Evaluate e normally; old s live until new value returns, release old owner and index on structural successful update, and the bound n only at the end of the loop, whose control may read its digits until then (DESIGN §15.13, open), never clone carried state implicitly.
4. Any refusal/failure in index/body stops with paid prefix, no new carry on failed body. Zero n returns seed without turn; final update/return structural.
5. Record bound/seed origins once, each index/turn commit and before/after carry refs with site/visit; cut cleanup and no partial result. Final count termination doesn't require paid false-test.

## C — conditional carry, no exposed index
1. “while s=seed test p matches choice.j do e”: seed evaluated once; evaluate p on current s at every test, including final false test.
2. If matching tag, quote/commit work-only (1,0) after successful test before e; if same-choice other ordinal, return current s structurally; wrong-kind/different choice gives none structurally.
3. Old s alive through p/e, new state only after e returns; no index construction, no new activation for loop turn, nested loop has separate scope.
4. Stop/fail in p, turn or e retains committed prefix; even identical state is another turn if predicate stays true. No general termination; finite W bounds number of paid turns.
5. Record test result/origin, turn Commit, old/new carry identity and structural publish/update; before-quote/hold/commit interruptions would need exact E3-style hooks, including paid turn without body on immediate stop.

All forms retain E3 primitive tariff, not actual E3 new syntax. Table from 0392 uses same counted turn fee plus row reserve and fills; no implicit table or loop optimisation preserves exact paid prefix. B can encode early search by a guarded no-op state for remaining turns; this produces correct early result but does not end the loop early. It can stop for fuel after discovering result; C and A stop at first false predicate. All six use explicit state value, ordinary helper call/read tariffs, no special free tuple destructure. No adopted numerical turn schedule.
