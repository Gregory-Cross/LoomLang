# The graph

**The rule** (as B quotes it): 43 points on a circle, red at distances 1, 2, 7, 10, 12, 13, 14, 16, 18, 20, 21; delete point 0; turn 16 red edges blue: 4–5, 5–6, 6–7, 7–8, 13–14, 14–15, 15–16, 16–17, 23–24, 24–25, 30–31, 33–34, 39–40, 40–41, 41–42, 11–32. B names as its source Ge, Jayasooriya, Qiu, Sun, Yuan, arXiv 2212.12630, Definition 1.2, which describes Exoo's graph of 1989.

**Is it quoted rightly? As far as I could see, yes, but I didn't see the paper's page itself.** This session can't reach arxiv.org.

| Part | Seen where |
|---|---|
| "Start with Cyclic(43), delete the vertex 0 … change the colours of the following sixteen edges" | search summaries of the arXiv text, not the page |
| blue distances; "fifteen edges of the red-length 1 and one edge of the red-length 21" | the same |
| the 16 edges one by one | only a public transcription of the paper on GitHub (Nexora88/Ramsey-Research-Engine, `rre/exoo.py`), read through a fetching tool. Equal to B's list |
| Exoo's own two pages (J. Graph Theory 13, 97–98) | NOT SEEN, by B neither; only the abstract, which names the bound 43 and a colouring of K₄₂ |

So: that the graph has no five of either kind is checked. That it is *Exoo's* rests on the transcription. The bound needs only the first.
Whoever can open arXiv should compare the 16 edges with Definition 1.2; it takes a minute.

**Own program** ([graph42.py](graph42.py), [count5.c](count5.c), written by a helper that was told not to look at B; output [out.txt](out.txt)). No pruning, all 850,668 five-sets.

| Graph | red / blue edges | all red | all blue |
|---|---|---:|---:|
| 43 points, before anything | 473 / 430 | 43 | 0 |
| point 0 deleted | 451 / 410 | 38 | 0 |
| **after the 16 changes** | **435 / 426** | **0** | **0** |

The 42 rows are equal to B's, number by number. Planted fault: with any one of the 16 changes left out, there are 1 to 3 red five-sets.

**Symmetry:** the graph has none but the identity, and none that swaps the colours (435 ≠ 426). The circle graph before the changes has 86.

**One pair changed** ([flips.py](flips.py), [flips.json](flips.json)): of the 861 possible changes 856 make a five of one kind. Only 1–40, 19–22, 21–22, 30–31 and 31–32 (numbered from 0) don't, so five more graphs without either kind come for free. INFERENCE from my check, and the compiled program says the same for these five.
