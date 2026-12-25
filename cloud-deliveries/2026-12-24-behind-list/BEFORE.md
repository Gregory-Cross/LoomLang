# What would make me say no, written before opening either delivery

Written from the task text alone, before any file of either delivery was opened. PROPOSED throughout: these are my criteria.

## A. A compiled run without its list of steps

The danger: a short record that a reader takes for the full one. I say NO if

1. a short record can be read, by a person or by a tool, as a full record or as a proof; the label must be in the record itself, not only on the screen;
2. the default changes: any run without the new option gives other bytes than before;
3. the short record says anything that the run did not measure (steps, memory, outcome), or keeps a word such as "checked" or "verified" for something that was only claimed;
4. a run that failed, was killed, ran out of disk or hit a limit leaves a record that looks finished, or an old record is left standing as if it were the new one;
5. an exit status 0 can come out of a failed run;
6. the compiled program can differ from the one that gives the full list, without the record saying so (another build option, another runtime);
7. two runs at once can mix their files, or a cleanup can remove a file that the tool did not make;
8. a name with a space, a quotation mark, a leading dash or a line break changes the command or forges a line of the record;
9. a program is left running after an interruption or a time limit;
10. a time comes from a clock that can be set back, or a time is sold as more exact than it is;
11. a test for one of these passes when its fault is planted.

GO with changes if a fault is small and I can mend it with a test seen to fail. NO if 1, 2, 3 or 6 needs a new design.

## B. Five programs, proved from the bytes of the file

The danger: "proved from the file" that is true of something else than the file, or true of nothing. I say NO if

1. the bytes in Lean are not the bytes of the shipped file, and no kept test compares them;
2. the reader in Lean is a different reader from the specification and the evaluator, and the difference is not named: one accepts what another refuses, or they give different programs;
3. a premise cannot be met, or is met only by documents that nobody runs, so that the theorem is empty;
4. a theorem is idle: it stays true when its premise is dropped, or its conclusion holds of every document;
5. the axioms are more than propext, Classical.choice and Quot.sound, or there is a sorry, a native_decide or a new axiom;
6. the conclusion speaks of a run of the definition in Lean and the public words say "the program you run", without naming the step between;
7. the statement hides a limit (size of the document, of the input, of the number of steps) that the public words leave out;
8. the public sentence makes a lay reader believe that the evaluator, the compiler or the machine was proved;
9. the proofs need more memory than a PC with 6 GB free can give, one Lean build at a time;
10. a planted fault in a program, in its bytes or in the reader leaves the proofs green.

GO with changes if the fault is in words or in one added premise. NO if 1, 3 or 5 is found.

## Both

NO for the join if A cannot go in without B or B without A, if a kept test that passed before now fails or no longer sees its planted fault, or if a commit holds a private name or address.
