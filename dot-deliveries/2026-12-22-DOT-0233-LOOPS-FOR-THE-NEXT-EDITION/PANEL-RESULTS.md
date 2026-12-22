# Finite model results

A and B identical. R = complete normalized logical record change, O = ordinary projection change, L = linked projection change. A dash = no change. Alternative F flat work; K wrong-kind before seed; H index-hit construction waiver (mode R in scripts). End, pair, and paid event count for frozen base; all full traces in A/B JSONL shards (TRACE-INDEX.json).

| ID | Case | End | Pair left | Commits | F | K | H |
|---|---|---|---|---:|---|---|---|
| P01 | zero | ["nat",7] | [87, 60] | 3 | — | — | — |
| P02 | one | ["nat",0] | [84, 59] | 5 | R+L | — | R+L |
| P03 | two | ["nat",1] | [81, 58] | 7 | R+L | — | R+L |
| P04 | three | ["nat",2] | [77, 56] | 9 | R+L | — | R+L |
| P05 | four | ["nat",7] | [73, 54] | 11 | R+L | — | R+L |
| P06 | non-natural bound | ["case","option",0,["tuple"]] | [87, 59] | 3 | — | R+L | — |
| P07 | non-natural seed with paid tuple | ["case","option",0,["tuple"]] | [80, 56] | 5 | — | R+L | — |
| P08 | non-natural seed stop | ["case","option",0,["tuple"]] | [0, 9] | 3 | — | R+L | — |
| P09 | zero seed stop | "work" | [0, 10] | 2 | — | — | — |
| P10 | entry work refused | "work" | [0, 0] | 0 | — | — | — |
| P11 | bound work refused | "work" | [0, 10] | 1 | — | — | — |
| P12 | both turn deficits | "work" | [0, 0] | 3 | R | — | R |
| P13 | turn construction deficit | "construction" | [87, 0] | 3 | R | — | R+O+L |
| P14 | first turn work deficit | "work" | [1, 60] | 3 | R+L | — | R |
| P15 | body read work deficit | "work" | [0, 59] | 4 | R+O+L | — | R+L |
| P16 | first turn exact otherwise | ["nat",0] | [0, 0] | 5 | R+L | — | R+L |
| P17 | second turn construction deficit | "construction" | [84, 0] | 5 | R+L | — | R+O+L |
| P18 | third turn width boundary | "construction" | [81, 1] | 7 | R+L | — | R+O+L |
| P19 | third turn exact C | ["nat",7] | [77, 0] | 9 | R+L | — | R+L |
| P20 | before first turn quote | "scheduled-before" | [87, 60] | 3 | — | — | — |
| P21 | after hold | "scheduled-hold" | [87, 60] | 3 | R | — | R |
| P22 | after commit | "scheduled-commit" | [85, 59] | 4 | R+L | — | R+L |
| P23 | after second commit | "scheduled-commit" | [82, 58] | 6 | R+L | — | R+L |
| P24 | unreached hook | ["nat",7] | [87, 60] | 3 | — | — | — |
| P25 | nested 2x2 | ["nat",1] | [67, 54] | 17 | R+L | — | R+L |
| P26 | nested inner bound from outer index | ["nat",1] | [65, 53] | 18 | R+L | — | R+L |
| P27 | nested outer zero | ["nat",7] | [87, 60] | 3 | — | — | — |
| P28 | nested inner cut | "work" | [0, 58] | 7 | R+L | — | R+L |
| P29 | loop in selected branch | ["nat",1] | [76, 56] | 9 | R+L | — | R+L |
| P30 | loop in unselected branch | ["case","option",0,["tuple"]] | [88, 60] | 2 | — | — | — |
| P31 | branch in loop select payload | ["nat",1] | [73, 54] | 11 | R+L | — | R+L |
| P32 | branch in loop wrong choice | ["case","option",0,["tuple"]] | [81, 58] | 7 | R+L | — | R+L |
| P33 | tuple producing | ["tuple",["tuple",["tuple"],["nat",0]],["nat",1]] | [69, 51] | 11 | R+L | — | R+L |
| P34 | tuple ordered repeated field | ["tuple",["nat",0],["nat",0]] | [78, 56] | 7 | R+L | — | R+L |
| P35 | tuple body refused | "construction" | [83, 1] | 6 | R+L | — | R+L |
| P36 | bound comes from call | ["nat",2] | [75, 56] | 11 | R+L | — | R+L |
| P37 | call bound cut | "work" | [0, 60] | 3 | — | — | — |
| P38 | call in body | ["nat",1] | [77, 58] | 11 | R+L | — | R+L |
| P39 | loop in argument | ["nat",1] | [79, 58] | 9 | R+L | — | R+L |
| P40 | let capture outer y | ["tuple",["tuple",["nat",7],["nat",0]],["nat",0]] | [57, 50] | 19 | R+L | — | R+L |

## Count totals

- base: {'attempts': 272, 'commits': 258, 'returns': 24, 'work': 8, 'construction': 4, 'scheduled-before': 1, 'scheduled-hold': 1, 'scheduled-commit': 2}
- F: {'attempts': 275, 'commits': 262, 'returns': 25, 'work': 7, 'construction': 4, 'scheduled-before': 1, 'scheduled-hold': 1, 'scheduled-commit': 2}
- K: {'attempts': 267, 'commits': 253, 'returns': 24, 'work': 8, 'construction': 4, 'scheduled-before': 1, 'scheduled-hold': 1, 'scheduled-commit': 2}
- R: {'attempts': 275, 'commits': 264, 'returns': 27, 'work': 8, 'scheduled-before': 1, 'scheduled-hold': 1, 'scheduled-commit': 2, 'construction': 1}
