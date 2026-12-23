# SOURCE: locations in bound reference/ocaml/src/program.ml
* 4099–4106: body and use records, use count and child edges; body zero denotes admitted pool, not a formed allocation.
* 4141–4171: drop advances through child edges; decrement uses and retire final owner; 4173–4199 drains holders, drops beneath a result, queues and purges dead bodies. Purge is delayed until the next Stage, so counting table entries is incorrect.
* 4201–4209: retained body and acquired holder; 4219–4224: drop binders of departing tail activation; 4226–4266: preflight Make, Bind, Acquire, Transfer, then finish; child increment at formation and result-held-before-consume.
* 4339–4366: owned seed and private Stage; no formed value in initial pool. 4502: scope release. 4743–4782: owner preparation, atomic root publication, then output/interruption, then consumed owners retire.
* 5835–5838: get alias obtains child body; 5988–5990: local binder transfer by let; 6089–6121: analysis selects payload owner, consumes subject. Miss/wrong tag release subject rather than keep it as a binder.
* 6374–6388: argument transfer and activation identity; 6414–6426: normal call continuation releases parameters and returns result, tail uses original continuation.
* 6482–6493: matched call incoming argument holders; 6612–6620: rule variables retain body and own new holders; 6627 onward release selected variables on return. Failure retains arguments until terminal view.
* 6758–6777: entry publishes parameter, return retains result; 6782–6803: stops/failure; 6809 and 6951: cleanup and projection.
* 4455–4485: exceptional recovery/drain is not an ordinary event and may need to reconstruct ownership after partially staged fault. The trial adds no authoritative record of this.
* 4783–4952: generic event W/C check, Reserve, Stage, Publish; 5126–5220 compare check; 5476–5563 natural arithmetic size check uses a temporary WorkHold. A live refusal there must release a reached WorkHold before returning.
* 4270–4284: written tail-site selection; no new frame policy in existing E3. A frame reservation bound is a new proposed accounting quantity, not a host stack measurement.
* Owner positions of the page correspond to holders, but extra frame positions are conservative estimates, not individual cells of the existing E3 heap. Host serializer buffers, digit arrays, tentative matching scratch, physical alias maps, and pre-entry validation are outside the logical live measure.
