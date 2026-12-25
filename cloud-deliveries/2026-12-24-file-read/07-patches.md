# 7. The patches, and one command

PROPOSED, nothing is installed. They go behind step 32 of [`whole-list`](https://github.com/Gregory-Cross/LoomLang/tree/e2562bc2b876da2b99ac0c9ecbe8cf859327e243/cloud-deliveries/2026-12-24-whole-list), whose series they need. **They touch only `reference/lean/E4` and `E4-shelf`.** No page, price, frozen file, example, or file of the owner's nine questions.

~~~sh
python3 -B add.py WHOLE_LIST SOURCE NEW_FOLDER                        # the 32 steps, then these four
python3 -B add.py WHOLE_LIST SOURCE NEW_FOLDER --yes 1,3,4 --not 23   # with the owner's answers, these four last
python3 -B add.py --behind CLONE WHOLE_LIST                           # the four alone, on a clone that has the whole list
~~~

`WHOLE_LIST` is the folder of that delivery. [add.py](add.py) lets its `apply.py` do the work, so all its looks hold here: the digest of each patch, each file before and after, line ends, path lengths, names that differ only in capitals. After a `STOP:` the source is untouched.

| | Step | From | Changed here |
|---:|---|---|---|
| 33 | `file-to-program` | file-to-program 20 | only places: item 47 of THEOREMS.md is 54 now, 46 is 53 |
| 34 | `shelf-from-files` | file-to-program 21 | only places, and the check's last condition joined with the whole list's |
| 35 | `file-read` | mine | see below |
| 36 | `two-small-programs` | mine | programs 03 and 06 ([09](09-more.md)) |

Made on the whole list at `e2562bc2`, its last commit, which has its report, and on main at `24500252`. It moved while I worked (one planted fault more in `check.py`); `add.py` said `STOP` before step 34 until I had fitted 34 to 36 anew. Trees: before 33 `a78c457cf4316515b7cdf09acb4f91c97a7aaa7e`, after 36 `8cf8cd10d393e4315512af8066ce6690c6572574`, with a yes to all `7ace3121e8b9b33e2e1961c544c222a7ed1d0c05`. The proof folders are the same bytes with and without the owner's answers.

SHA-256, message and tree of each: [plan.json](plan.json).

**35 changes**

- `Written.lean`: the width of a number is its count of digits; the head says that the rules don't decide what is allowed, and lists what they leave out.
- `Shelf4/FromFile`: `prime_any`, `pell_any` and `code_any` for every profile that the reader takes.
- `Decode.lean`: `dot_same`. No change of the reader.
- `checks/Trees.lean`, check 10. `checks/check.py`: the faults work again ([06](06-faults.md)), and one more is kept.
- README of `E4-shelf`: what *carries* means, that the documents ask for edition 3, which program 10 is meant, and that three statements are idle.
- `checks/Audit.lean` writes the theorems for any file out in full, so that a weakened one is refused even if somebody writes the fingerprints anew.
- The lists of statements and fingerprints, written anew after reading what moved ([04](04-reader.md)).

**Not in it: `22-text-from-file`.** It needs `E4-text` of `text-theorem-five`, which the whole list doesn't have. It waits for that folder; its own file isn't touched by 35. NOT RUN here.

**33 without 35** leaves check 3 of `E4` red: eleven older fingerprints move there, and 34 breaks the faults of `E4-shelf`. So take all four, or none.

## The second reading of the judge

`judge-read`'s patch 22 isn't in the whole list. It applies behind 36 but for one line in the list of `E4-shelf`. [beside/22-judge-read-fitted.patch](beside/22-judge-read-fitted.patch) is the same patch with that line at its place, PROPOSED, `git apply --index`, with that delivery's own message. It isn't in `add.py`: whether it goes in is asked there. My patches need it in nothing.
