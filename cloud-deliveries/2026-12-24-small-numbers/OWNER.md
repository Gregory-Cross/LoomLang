# For the owner: can Loom programs be much faster, and is it worth it?

*Proposed; you decide. Measured on one Linux computer on 25 December 2026. Nothing was built into the compiler.*

**What we wanted to know.** A program written by hand did the same as ours, at the same prices, 300 times sooner. We thought: ours is slow because it treats each number as if it could have a million digits.

**What came out.** That isn't the reason. A small trial translator, which treats every number just as carefully as ours, is already 30 to 60 times faster. The slow part is that our programs ask the same questions again at each step, though the answers never change. A translator can answer them once, beforehand. Treating small numbers simply gives a further 3 times, and a quick look at each number is enough for that; nothing has to be proved beforehand.

**The surprise.** We believed that all this helps only if a program leaves out its list of steps, since writing the list takes nearly all the time. But the list can be written in the same way: most of each line is always the same.

| The graph on 42 points | Today | Trial |
|---|---:|---:|
| with the full list of steps, 6 GB | 33 seconds | **1 second, the same list, letter by letter** |
| without the list | 0.7 seconds | 0.001 seconds |

In 6,723 comparisons without the list the trial gave the same answers, prices and stopping points as today's programs. With the list it was compared in nine runs, and it can't do everything yet: not a run that stops early, for example.

**What it would cost.** A finished form is 10 to 20 pieces of work, each of half an hour to an hour and a half, and the proof that a translated program is right would have to be written anew: larger than the one we have. That proof would then trust fewer things than today's. If the language changes afterwards, a part is done again.

**What I would do:** first finish the language and today's translator. Then build the new form, with the list. Not now, and not in a hurry: exactness comes first, and no problem that you have named is too slow today.

## Three questions

1. **Shall the translator stay as it is until the language is complete?** That means until you have decided about negative numbers and a memory limit. *My lean: yes. Both change what each step does.*
2. **Shall the fast form that comes afterwards be the one with the full list?** The other choice is a quick helper without the list, sooner and cheaper, but only for trying things out. *My lean: the one with the list. The list is what makes Loom different.*
3. **Shall we finish today's proof for the last kind of programs, and then stop extending it?** *My lean: yes. Then today's way is proved whole and can judge the new one.*

*What would change my mind: a problem you want to try next month whose run is too long today. Then the quick helper comes first.*
