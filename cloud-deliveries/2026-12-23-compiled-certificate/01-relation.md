# What must hold between a program and its C text

Written from the writer (`a1_emit.py`, `calls.py`, `arms.py`, `shared.py`) and the runtime (`a1.h`, `a1_runtime.c`, `a1_case.h`,
`a1_analysis.h`, `a1_rules.h`, `live.c`) at commit 93fdc26, and committed before the contributor's branches were opened. Every statement
is SOURCE (read in those files) unless it says otherwise.

Words. *Text*: the generated C file. *Image*: the constant tables in it. *Body*: one C function `root` or `definition_f`. *Cell*: one
element of a body's array `frame`. *Ticket*: the runtime's entry for one owned value. *Offer*: all that varies between starts of one program
(pool, admissions, offered handle, grants, observer and selection, schedule).

## Where the record comes from

The text never prints. Each record line is printed by the runtime when a body calls `a1_step`, `a1_tail`, `a1_enter`, `a1_select`,
`a1_match`, `a1_bind` (E3 only) or `a1_project`. A line is a function of the image's row, the offer and the runtime's state. So
two texts have equal records for every offer if they present the same image up to numbering and make the same sequence of helper calls,
up to numbering, for every sequence of answers of the helpers. That is a simulation, not an equality of texts.

## R1. The image

1. Node 0 is `entry`. There is a bijection between the other rows and the sites of the program (with a shared operand: a surjection, and
   `first` names the least row of each site). Each row has its site's `occ`, `site`, `definition`, `literal`, operation, arity, `callee`.
2. `args[j]`, `parent` and `position` are the tree. The runtime refuses (`valid`) if they disagree with each other, if a child does not
   come before its parent, or if the last child is not the row before. It does NOT compare them with the program.
3. `formals` are the callee's parameter names in order; they are printed in the call's line.
4. A `local` has the cell of its binder in `binding`, and in `binder_site` the row of the let, analysis or rules, or 0 for a formal.
   0 or not 0 decides how the line of the read is spelled, so a right cell with a wrong `binder_site` is a wrong record.
5. `dest` is where the runtime itself writes. The body must agree with it at every use.
6. Tags: the numbers of the choice and alternative; `arms`, `heads`, `choices`, `declared`, `spoiled`, `report`, `ruled`, `screened`.
7. `written` lists the literal rows in the document's order. The order decides which ground is found first. The runtime
   checks that they are literals and how many, not that they are distinct or ordered.
8. `subject`, `profile`, `edition`, entry's name and binder. A wrong one gives a refusal instead of a record.
9. Every count is the length of its array, `visits` has one element for each node, and no array is shorter than what the runtime reads.

## R2. The bodies

For each definition, for each path through its tree:

1. Order: children from left to right, then the site's own `step`. A let: value, `bind`, body, release of the variable. An analysis: `enter`,
   subject, `select`, then the arm whose number the call returned, then what follows. Rules: `match`, then that body.
2. The number of a step is a site of this definition, each site has exactly one step on each path that contains it.
3. A call: `open` BEFORE its first argument (the runtime puts producers into the open set), arguments, `step`, the copies of the argument
   cells in order, the clearing of those cells, and the function of the callee with the same site number and that array.
4. A self call in tail position: `tail`, releases, `jump`, `goto body`. This is visible: `tail` has no depth test. A frame
   call in its place gives the same record up to 63 nested calls and another one after that. A program that is wrong here
   is right for all small numbers.
5. A `release` empties a cell that is full and is not read afterwards. Its order is not in the record, but when a run stops
   the runtime counts what is held, and the release makes the space of tickets free again.
6. Cells: two values that are full at one time have different cells, and a step writes only an empty cell. A production build does not test
   that; it would overwrite the only handle of a ticket. The record would then stay right until the overwritten value is read or
   the tickets run out.
7. The value returned is in the root site's cell, moved once.

## R3. Stops

Each helper that can answer false or -1 is tested, and the false branch goes to `stop` with no other helper between. `stop` tests
`fault` first, sweeps every cell of the frame from the last to the first with `cleanup=true`, abandons the open sets of this
activation, and returns false; in the root it releases the projection and either returns INCOMPLETE (no projection) or projects the stop.
The caller, which gets false, does the same. If `root` did not call `a1_project` after a stop, the last line would be missing. If a
body went on after a stop, more events would be printed. None of this shows on a start that ends normally.

## R4. Sizes that depend on depth

`tickets` has at least one more than the most tickets live at one time, over at most 64 nested frames; the same for `sets`,
`positions` and `subjects`. Too small is a fault at some depth only. Larger is harmless for the record. Capacity is not printed.

## R5. The C text as C

1. The text includes `a1.h`, defines no macro, and names nothing that the headers or the runtime also define.
2. It is compiled with the flags that the edition needs (`LOOM_A1`, `LOOM_A2`, `LOOM_A3`), the same as the runtime's file.
   With other flags `node` and `image` have other members, and the initializer has another meaning.
3. Names in strings: bytes, escapes and octal groups. A trigraph or a hex escape would run into the next character.
4. No undefined behaviour in the body: `b` is set before it is read, an index is below its array's length.
5. The C stack holds 64 frames of generated functions. The runtime counts frames, not bytes.

## R6. What is not in the record and still must be right

The runtime's own count of owners (`live.c`): held before close, walk equal to held, all released after. The names in
`a1_cell_name` and `a1_cell_full` appear only in a fault's diagnostic, not in a record of a sound run.

## What the relation needs from the runtime, in one sentence

Each helper, called in a state in which its cells are as R2 says, prints the line that the reference prints for that site, changes
only the cells that its row names, answers false exactly when the reference stops there, and after such an answer
prints nothing but what the stop needs.

INFERENCE. R2.4, R2.6 and R4 are the places where a fault escapes tests on small numbers; R3 those where it escapes tests of runs that finish;
R1.4 and R1.7 those where it escapes one observer or one kind of offer.
