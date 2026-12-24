# What was found

SOURCE: runs here, unless marked.

## 1. The tool, read line by line

Its counting is right wherever I tried it: two runs worked out by hand before I opened it ([hand/HAND.md](hand/HAND.md)), at every step and both ways; five more in which something is shared, dies late or is held by a waiting call ([checks/five.py](checks/five.py), three ways each); and a second count that I wrote apart from it for the browser. Four mends, none in a number:

| Found | Now |
|---|---|
| A record without its last line, or with half of it: "The run ended: None" | "broken off" |
| **3 and 99.** It asks for the start, but neither the answer nor `--help` said why. With the neighbour's start it prints 3 instead of 99 without a word | the answer ends with "This holds for this start: another program can write the same record and have another peak"; `--help` gives the pair and says that it cannot notice a wrong start |
| With one file it printed the whole help | it says that it needs two, and why |
| Its test had none of these | it has; the delivered tool fails it in four places |

On all 1,725 frozen records of editions 3 and 4 the mended tool gives the same rows and ending as the delivered one ([results/sets.txt](results/sets.txt)).

INFERENCE: no tool can notice the wrong start of such a pair, since the records are the same bytes. Only an item in the record for an open `let` would help; that is a question for an edition.

Read and left alone: a wrong digit in a value can pass (it checks no sums, and says so in its report); names from a document go to the terminal as they are.

My three places where it might have been wrong: early or double release: no. Wrong start: yes, above. What the peak is taken over: a refused request doesn't count, the first of equal peaks is named, both as the draft says.

## 2. The browser against the tool

| | Runs | Steps, each both ways | Differ |
|---|---|---|---|
| the shelf | 48 | 70,502 | 0 |
| the page's examples | 19 | 138 | 0 |
| 200 drawn programs, seed 1 | 200 | 33,885 | 0 |
| seeds 2 and 3 | 400 | 64,089 | 0 |

Every step in its four numbers, then the peak and its step ([results/alive.txt](results/alive.txt)). In Chromium the numbers that the page *shows* at the peak were read back too: 532 peaks, 0 differ ([results/browser.txt](results/browser.txt)).

The limit: 300,000 steps. After that the page says that it no longer counts, and goes on stepping. The longest run of the shelf has 11,716. For 500,000 steps counting took 0.6 to 0.9 s more in Node.

## 3. The playground's own tests

`compare.mjs`: 3,101 runs in nine parts, 0 differ, and the output is the same byte for byte before and after. `edition4.mjs`: as by hand, before and after. `check_pages.py`: 460 as printed, 0 not ([results/own-tests.txt](results/own-tests.txt)).

## 4. Planted faults

Seven, one at a time; each is seen by at least one of three tests ([results/plant.txt](results/plant.txt)). The last of equal peaks is seen only by the drawn programs, the wrong way round of the switch only in the browser.

## 5. Two visitors

Two subagents that knew only the front page's idea of Loom. Both answered: program 15 needs more (780 against 113), because its definitions end by calling each other and every caller waits; it is no rule, no limit, not bytes. The second worked out three steps of example 10 by hand, and all three added up.

The first stumbled over fourteen things. **The worst was real:** the page's list "Waiting for it" named one call where the count said 74, because the playground's evaluator drops such callers on edition 4. The page now says how many it doesn't list, and why. Also mended: the names of the parts, what a tuple costs, that the input is free, the words of the switch, the height of the curve, its two marks, the grey button, and equal peaks. After the second visitor: what a call adds, what holds after the result, and the caption at 360 pixels. **These last changes were shown to nobody.**

## 6. The words

Four sentences, on the page. They need two words that the front page doesn't have under these names: tuple ("groups of values (tuples)" in its table) and call ("functions that can call themselves").
