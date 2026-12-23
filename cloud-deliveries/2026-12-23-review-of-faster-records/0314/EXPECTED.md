# Written before any build or run of mine (2026-12-23T07:04:46Z, base e28a039)

I had read the writer, the author's REPORT, FAULTS, CHOSEN and OPEN-FAULTS, and none of the author's scripts. T1: 200 start files of edition 3. T2: the repository's own checks. T3: 52 documents of 0304 and 132 of 0320. A17: the author's 17.

| | what is wrong (own_faults.py) | T1 | T2 | T3 | A17 |
|---|---|---|---|---|---|
| F01 | add and sub exchanged in the symbolic deficit | yes | yes | yes | yes |
| F02 | operands exchanged in the evidence | yes | yes | yes | yes |
| F03 | scheduled stop always says visit 1 | no | yes (e3_stops) | yes | yes (visit 2 before quote) |
| F04 | sure deficit of unknown size called undetermined | unsure: yes | unsure | unsure | unsure |
| F05 | position from the third slot on | yes | yes | yes | unsure |
| F06 | get of a formed part names the tuple | yes | yes | yes | unsure |
| F07 | built-in part of a printed value without tag | yes | yes | yes | unsure |
| F08 | add and sub exchanged under a scheduled hold | no | yes (e3_stops) | yes | **no** |
| F09 | cuts outermost first | yes | yes | yes | unsure |
| F10 | parameter bound at 1 after a jump of the entry | unsure | yes (a1_jumps) | yes | unsure |
| F11 | contributions exchanged in compare of wrong kinds | yes | yes | yes | unsure |
| F12 | comma by place | no | no | no | no: equal on every run, since an operand before the running one always holds its value |

The author's faults: 145 of 150 keys reachable; T1 misses 9 (K021 K024 K034 K058 K070 K093 K122 K145 K146). I expect T2 to see most of them: K024 in e3_stops, K021 K058 K093 K122 K145 in e3_offer (rows root-*), K146 in e3_offer or a1_offer; K034 and K070 (a natural or a tuple as subject) in a1_analysis. The 132 have a pre-entry report of each kind and a scheduled stop, so they see all but perhaps K034 and K070. So the 17 add nothing, or one document, beside T1, T2 and T3.
K003, K113 and K133 are in E1/E2 images: a1_form and a1_kinds see K003 and K113; no image of today sees K133 or K008.
