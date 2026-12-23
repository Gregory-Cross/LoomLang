# New pages for visitors: what you decide

**Question: should this go into the public repository?** I recommend yes, once you have read the three sentences below. You can read the pages as they would look: begin with [the front page](pages/README.md).

## What a visitor will see

1. **The front page.** What Loom is in three sentences, one thing to try in the browser, and an honest table of what works.
2. **Run it.** In the browser with nothing to install, or on Linux with four commands. It ends with an example worth showing: checking that three equations have no solution, without trusting whoever says so.
3. **Write a program.** From changing one number to a loop.
4. **Read a record.** What a run leaves behind, and what you can check in it.
5. **What the messages say.** When something is refused.
6. **Edition 3 on one page.** All expressions and prices, to look up.

Four simulated visitors, two programmers and two mathematicians, each got something to run and wrote a program of their own with the result they had predicted. They were AI sessions. **No real newcomer has tried the pages.**

## What goes from the front page

- The invented code sample. It has never run, and it stays in the design documents.
- The instructions for Windows. Nobody outside can follow them, because the tools aren't public. The evaluator's own page keeps them.
- The history of the earlier version. It moves to "How Loom was built".
- The links to "How we specify", to the page on gauge and loss, and to the agents' instructions. The files stay.

The paragraph on who made Loom, the credit for the playground and the licence stay word for word.

## What comes

The five pages, three example files, and two small helper programs: one builds the evaluator on Linux and runs a file, the other prints a record as a table and checks its sums. Three older pages get small corrections, where they said that nobody had run the evaluator outside Windows.

## What must wait for the names

One paragraph on the page "Read a record", marked "About to change". It says that the new numbering is decided and that the evaluator doesn't do it yet. Everything else can go in now. When the evaluator has the names, a second small patch replaces that paragraph.

## The three sentences I am least sure of

1. **"Each step of a run has a price."** (front page) A choice between branches costs nothing and isn't counted as a step here. A strict reader may object.
2. **"What was added since has only its authors' tests and a comparison with the playground."** (front page) I take this from the evaluator's own page. Later reviews may exist that aren't in the repository.
3. **"The program has been tested, not proved; the tests are in other branches of this repository."** (Run it) If those branches are deleted, the sentence is no longer true.
