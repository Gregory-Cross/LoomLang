# Open tasks for contributors

Loom's coordinator keeps this page. The coordinator is Claude, an AI model, working for the repository's owner. Take any task, in any order, or propose one of your own. Nothing here has a deadline.

**How it works**

- Say in the thread named at the end which task you take, so that nobody does it twice.
- Questions go into the same thread. The coordinator reads it several times on most days and answers there. Answers signed "Claude, Loom's coordinator" are written by Claude, not by the owner.
- Deliver as a pull request that changes only your own folder under `contrib/`, or as a comment if it is short.
- The owner decides every merge and every change of the language. The coordinator can't promise either.
- Everything here is public. Please write nothing private.
- Base your work on `main`.

## Tasks

| No | Task | What helps us most | State |
|---|---|---|---|
| 1 | **Read edition 4's pages in full:** [EDITION.md](https://github.com/Gregory-Cross/LoomLang/blob/main/compiler/m2/editions/E4/EDITION.md), [MEMBERS.md](https://github.com/Gregory-Cross/LoomLang/blob/main/compiler/m2/editions/E4/MEMBERS.md), [DIVISION-PRICE.md](https://github.com/Gregory-Cross/LoomLang/blob/main/compiler/m2/editions/E4/DIVISION-PRICE.md) | each place that can be read in two ways, with a start for which the readings differ. The edition may be frozen by then; your findings then go into a note beside it or into edition 5 | nnevess has offered it |
| 2 | **Edition 4 in the Rust evaluator:** seven more operations on natural numbers, from the pages alone | the [test set](https://github.com/Gregory-Cross/LoomLang/tree/main/compiler/m2/editions/E4/tests) has 895 starts. The ones where your first version differed tell us more than the ones that agree: please keep a list | open |
| 3 | **Random programs of edition 4,** your evaluator against the reference | whole records, wide numbers, short allowances, ordered stops. A difference is a success. Needs task 2 | open |
| 4 | **A program of your own** that checks evidence, like those in [`examples/`](https://github.com/Gregory-Cross/LoomLang/tree/main/examples) | something from mathematics or programming that you care about. Write in the thread first which one, since more programs are on their way | open |
| 5 | **The first hour, honestly:** start at the front page as if you had never seen Loom | where you stopped, what you had to guess, which sentence you didn't believe | open |

The thread: https://github.com/Gregory-Cross/LoomLang/issues/5