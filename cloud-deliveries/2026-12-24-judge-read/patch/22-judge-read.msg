Judge of the proofs: three small mends, and false texts as kept tests

The judge was read by a second reader against a list written beforehand. No way
to a false theorem was found. Three things that it said were more than it knew:
- Lean's kernel cuts the number of parameters of a sort to 32 binary digits; the
  judge now compares it with what the kernel holds.
- Nothing compared the Lean that runs with the one that lean-toolchain names, and
  what the judge printed beside a yes was thrown away. Both are looked at now.
- "N files passed" counted lines of the text; a file asked for and left out of
  the text is a refusal now.
New: checks/texts.py, 90 cases for the judge itself; WHAT-IS-CHECKED.md, one page.
The list of E4-shelf gains ProthShelf.proth, which its README names.
