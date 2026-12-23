import sys
from pathlib import Path
T=Path(sys.argv[1])
def ed(f,*prs):
    p=T/f; t=p.read_bytes().decode()
    for a,b in prs:
        assert t.count(a)==1,(f,t.count(a),a[:80]); t=t.replace(a,b)
    p.write_bytes(t.encode())
ed("reference/ocaml/src/program.ml",
 ("then make Short (Some (a+4)) bound (scale 8 p) twice common",
  "then make Short (Some (a+4)) bound (scale 8 p)\n            (if Option.is_none zero_mark then twice else Nat.of_int bound (* E4: a digits of the remainder, one 0 and three cells *)) common"),
 ("else Widths.Interval (bound 5, bound plan.bound) in","else Widths.Interval (bound (max 5 (x-y+4)), bound plan.bound) in"),
 ("""  (* The steps of and, or, xor. The one line that decides their price:
     r + 1 is the count of the review of prices, 2 * (widest + 1) the draft's. *)
  let bitwise_steps ~r ~widest = ignore widest; r + 1

""",""),
 ("(n (bitwise_steps ~r ~widest))","(n (r + 1))"),
 ("""  (* A limit of this build, and its own choice: a left shift or a product
     forms at most as many binary digits as a start can have bytes (input_bound in driver.ml).
""","""  (* A limit of this build, and its own choice: a number that a4-pair forms has at
     most as many binary digits as a start can have bytes (input_bound in driver.ml).
"""),
)
ed("reference/ocaml/PROGRAM-INPUT.md",
 ("""The steps of `and`, `or` and `xor` are R+1, PROPOSED by the review of prices; the draft has 2(max(a,b)+1). `bitwise_steps` in `src/program.ml` is the one line that decides it.
""","""The steps of `and`, `or` and `xor` are R+1, and those of a division of a shorter number by a longer one are R (owner, 2026-12-23).
"""))
ed("compiler/m2/runtime/a4_nat.c",
 ("PROPOSED, for a later edition.","They belong to edition 4."),
 ("""/* The steps of AND, OR and XOR. Not decided yet, so it stands here and nowhere else: 2*(m+1) are the two scans that the page reserves, R+1 are the
   steps that they make together. m and R are the widths of the longer operand and of the highest column at which the result can have a 1. */
#define A4_BIT_STEPS(m,R) ((R)+1)
""","""/* The steps of AND, OR and XOR: the size pass goes down from column R-1 to column c-1 and the emission up from 0 to c-1, together R+1. R-1 is the
   highest column at which the result can have a 1. */
#define A4_BIT_STEPS(R) ((R)+1)
"""),
 ("""rounds of 3B+1 steps (shift, compare, subtract, one digit of the quotient) and visits the b places of the remainder. The""","""rounds of 3B+1 steps (shift, compare, subtract, one digit of the quotient) and visits the b places of the remainder. The""") if False else ("Two passes and the 3 cells of the tuple make 2B+2K(3B+1)+2b+3 = 6KB+2K+4B+1.\n","Two passes and the 3 cells of the tuple make 2B+2K(3B+1)+2b+3 = 6KB+2K+4B+1.\n   The row A4_SHORT has no size pass: a digits of the remainder, one digit 0 and the 3 cells of the tuple make a+4 = R.\n"),
 ("     short          4a+b+12 + 8p                   <= 5M/64 + 12 + 8p\n","     short          3a+b+8 + 8p                    <= 4M/64 + 8 + 8p\n"),
 ("""     AND, OR, XOR   a+b+R+2m+2 + 4p, R <= m        <= 5M/64 + 2 + 4p, and less with R+1 in place of 2m+2
""","""     AND, OR, XOR   a+b+2R+1 + 4p, R <= m          <= 4M/64 + 1 + 4p
"""),
 ("R=3+(a<b ? 1 : a-b+1)+least; T=8*p; gamma=2*R;","R=3+(a<b ? 1 : a-b+1)+least; T=8*p; gamma=R; /* of a short division: it goes once over its R cells */"),
 ("lo=b==1 ? a+4 : 5; hi=b==1 ? a+4 : R;","lo=b==1 ? a+4 : a-b>1 ? a-b+4 : 5; hi=R; /* the quotient has a-b digits or one more */"),
)
p=T/"compiler/m2/runtime/a4_nat.c"; t=p.read_text(); assert t.count("A4_BIT_STEPS(m,R)")==3; p.write_text(t.replace("A4_BIT_STEPS(m,R)","A4_BIT_STEPS(R)"))
ed("compiler/m2/runtime/a4_nat.h",
 ("""The set is a safe enclosure. It can hold numbers that never occur: for the row A4_FUNDED
   it is 5..R, and at the widths (3,2) no division gives 7. */""","""Each number in it occurs, but for one: the row
   A4_FUNDED has max(5,a-b+4)..R, and at the widths (3,2) no division gives 7. */"""),
)
ed("compiler/m2/runtime/a4_event.h",
 ("it does when the digits of a sum find no room in the editions before (whether the edition should have a line for it is open). */","it does when the digits of a sum find no room in the editions before (E4-e, \"No room for the buffer\"). */"),
)
