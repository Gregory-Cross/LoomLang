# What each variant asks of a compiled program

No compiled program was built or run: everything here is INFERENCE from the text and from `compiler/m2`, and every cost is an **estimate**.

## Where it must let go of what

| Place | Scope | Last read |
|---|---|---|
| start of a body, after the Commit of the call or entry | – | each parameter that the body doesn't read |
| a rule is selected | – | the parameters, and each variable that the body doesn't read |
| start of the body of a let | – | the new name, if the body doesn't read it |
| after a read, once its result is held | – | the name, if it can't be read after that site |
| start of a branch or else | – | each name that can't be read any more in it or after it, and an unread payload |
| an analysis gives none (outside subject) | – | each name that only its branches read |
| end of a let or branch | its name | – |
| end of a body | parameters, variables | – |
| after the Commit of a jump | all names of the old activation | – |
| after every event; at every selection | the operands; the subject | the same |

**Can it be read off before the run?** Yes, both. The table of the text gives for each site the names that can still be read after it, in one pass from the end to the start. What the run decides is only which branch it enters, and each branch has its own fixed list. One case needs care: a child that both positions of an operation name. In its first run nothing from outside may end. If the compiler writes the code of the child twice, each copy has its own list. If it shares the code, the first run needs a mark.

**When exactly?** Only the checks against L look at the amount alive. So a build may move a release anywhere up to the next event that forms a value or opens an activation. It may also keep the storage longer, but then the subtraction from V must still happen in time, including for everything that hangs on the value. That needs the count of owners as if the holder were gone.

## Cost

| | Scope | Last read |
|---|---|---|
| Release places in the text, 3,000 drawn programs with 247,332 sites (`checks/release_points.py`) | 97,227 | 132,225, that is 36 % more |
| Releases carried out | one for each name bound | the same number, earlier |
| Code for each place (estimate) | one call of `a1_release` with a fixed slot and a test, about 20 bytes | the same |
| Time (estimate) | nothing beyond E3's own releases | none beyond scope. At a last read the holder can be handed over instead of copied and released, which saves one addition and one subtraction |
| Analysis when compiling (estimate) | none | one pass with sets, about n·log² n for n sites. In the reference evaluator it is 73 lines |

SOURCE: `compiler/m2/machine/a1_emit.py` already writes such a line for each release (`a1_release(r,&f,slot,false)`), in the order of the scopes. The drawn programs contain many unread names and outside subjects, more than real ones would, so 36 % is likely high for real programs.

Both variants need, for each formation and call, one addition and one comparison with L, and one subtraction for each death and return. Rooms are constants of the compiled program under both. INFERENCE: because the number of places held is never more than the room under either rule, a fixed frame for each activation is enough for both.

**What an optimizer loses.** Under last read, a change that adds, moves or removes a read moves a release. An optimizer that does so must keep the release points of the original text for the count. Under scope it must keep only the ends of scopes. This makes optimizing harder and rules nothing out.
