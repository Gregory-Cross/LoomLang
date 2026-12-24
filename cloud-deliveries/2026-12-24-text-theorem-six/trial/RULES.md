# What the emitter writes for a definition by rules (edition 4)

SOURCE: `machine/arms.py`, `machine/calls.py`, and the two texts here, printed by the emitter: `rules-two` (two rules, no jump, no driver) and `rules-jump` (four and two rules, a jump, a driver, patterns two deep, a head with a place without a variable, a let in a body). Written by `two.py`.

Sites and rows
- The bodies stand in written order, each numbered operands first, then ONE more row, the last of the definition: `{"rules.","DEF.rules.",NULL,RULES,0,0,0,0,"DEF",NULL,ARITY,0,DEST,args_I,NULL,0,CHOICE,ALTERNATIVE,NULL,heads_I}`.
  occ `rules.`, place `DEF.rules.`; parent 0, position 0; ARITY = number of rules; binding 0; DEST = the last cell of the frame, where all bodies leave their value; formals NULL; binder 0; CHOICE = number of parameters; ALTERNATIVE = number of rules; arms NULL; `heads_I`. In every other row the last column is NULL.
- The root of body k is child k+1 of row I (parent I, position k+1). `args_I[]` = the rows of the bodies.
- A local that reads a rule's variable: `binding` = that variable's cell, `binder` column = I (the RULES row). A parameter has no name in a body.

Arrays, directly behind `args_I` (before `args` of the next row; the order inside: args_I, arms_I, tags_I, heads_I; a row has either arms or heads)
- `static const struct case_tag tags_I[]={{choice,j},...,{0,0}};` : all tags of all places of all heads in written order, each place from outside to inside; choice = number in `choices`. Always one `{0,0}` at the end. (j >= 2^63 gets a `u`.)
- `static const pattern heads_I[]={{tags_I+OFFSET,DEPTH,CELL,"DEF.rK.x"},...,{tags_I+TOTAL,0,0,NULL}};` : rule after rule, one row for each parameter. OFFSET = number of tags before; DEPTH = tags of this place; a variable: its cell and `"DEF.rK.VAR"` ; a pattern that ends in a constructor without payload (`con0`): cell 0 and NULL. One closing row.
- `static const size_t ruled[]={I,...};` : the RULES rows, in the order of the definitions. No trailing 0. It exists only if there is one. Place: behind `spoiled[]` and, if there, `first[]`; before `nodes[]`.
- image, last three columns: `subjects,subject_count,NULL,ruled,N};` (screened NULL, then `ruled` or `NULL`, then the count or 0).

Cells
- 0..a-1 parameters; from a on the variables; then the temporaries; last the value.
- In each rule its variables take cells a, a+1, ... in the order of the parameters, places without a variable skipped; then the lets and arms of that body. The rules share these cells (maximum over the rules). The temporaries of every body begin at the same cell.
- Names of cells: a variable's own (`DEF.rK.x`) if only one binder uses the cell, else `DEF.cell.N`.

Lines of `definition_F`
- `int b;` is there. `a1_receive`..., `a1_close(r,&f);`, `body:` if there is a jump, then
  `b=a1_match(r,&f,I); if(b<0) goto stop;`, `if(b==0) {` body 0 `} else if(b==1) {` body 1 ... `}`.
- At the end of each body that gives a value: the cells of the head's variables are released, the LAST first (`a1_release(r,&f,C,false)`).
- In a body, last calls jump or are handed over: behind `a1_tail` lets/arms (innermost first), then the head's variables (last first), then parameters (last first), then `a1_jump`/`a1_hand`.
- Behind the chain: `a1_return(r,&f,DEST)`, the parameters released (last first), `return true;`. All that is left out if no body gives a value. No `a1_enter`, no `a1_select`, no subject table for the search.
- A jump goes to `body:`, that is in front of `a1_match`.
- A definition with rules can't be the entry.

`a1_match(r,&f,I)` (runtime `a1_rules.h`), true at production flags
- asks: `f->bound==r->prefix` (nothing paid since entry or jump), each parameter has a ticket with `assigned` and `payer`; a rule fits; the head's cells are empty; room in the ticket table for all variables. Each failure sets `r->fault` and gives -1 (exit 2).
- sends one line (`transition rule-selection`), else `r->resource`/`transport_stop` and -1 (exit 3), nothing moved.
- then fills the head's cells in order with the payload blocks. The parameters keep their values. No price, no visit, no prefix, no activation.
- A search that was found has no visits of its own: `visits[I]` stays 0.
