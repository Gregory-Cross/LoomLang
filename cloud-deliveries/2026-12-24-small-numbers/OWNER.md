# For the owner: can Loom programs be much faster, and is it worth it?

*Proposed; you decide. Measured on one Linux computer on 25 December 2026. Nothing was built into the compiler.*

**In short: yes, very much, also with the full list of steps. Worth it: yes, but only after the language is complete.**

**What we wanted to know.** Our compiler turns a Loom program into one that the computer runs directly. A program written by hand did the same as ours, some 300 times sooner. It counted the same price for each step; a price is Loom's own number, no money and no time. We thought ours was slow because it is ready for numbers of any length.

**What came out.** That isn't the reason. I wrote a small **trial compiler**. Its programs are ready for numbers of any length too, and are already 30 to 60 times faster. Ours ask the same questions again at each step, though the answers never change; the trial answers them once, beforehand. Short cuts for small numbers and for paying come on top. How much they add differs from program to program.

**The surprise.** We believed that all this helps only without the list of steps, since writing the list takes nearly all the time. But most of each line of the list is always the same, so it can be prepared too.

| Checking that a graph on 42 points has no five points all joined and no five all apart | Today | Trial |
|---|---:|---:|
| with the list of steps, a text of 6 GB | 33 seconds | **1 second** |
| without the list | 0.7 seconds | 0.001 seconds |

**Is it right?** Without the list, 6,723 comparisons with today's programs all agreed: answer, price, and the place where a run stops if its allowance is too small. With the list only nine runs were compared. All nine lists were the same, letter by letter, but that form is less complete: it can't yet stop early, for example.

**What it would cost.** 10 to 20 pieces of work, each of half an hour to an hour and a half. On top comes a new proof that the compiled programs are right: 5,000 to 9,000 lines, where today's has 5,000. These are estimates. If the language changes afterwards, a part is done again.

## Three questions

1. **Shall the compiler stay as it is until you have decided about negative numbers and a memory limit?** *My lean: yes. Both change what each step does, and no problem that I know of is too slow today.*
2. **Shall the fast compiler that comes afterwards write the full list?** The other choice is a quick helper without the list, 3 to 5 pieces of work, only for trying things out. *My lean: with the list. It is what makes Loom different.*
3. **Shall we finish today's proof for programs whose definitions go by cases ("rules"), 600 to 800 lines, and then stop extending it?** *My lean: yes. While the new compiler is built, we need the old one to compare it with, and it should be the one we can trust most. That proof still takes some things for granted about the C language and our library.*

*What would change my mind: a problem you want to try next month whose run is too long today. Then the quick helper comes first.*
