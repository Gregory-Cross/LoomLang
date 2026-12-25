import Shelf4.FromFile.Sum
import Shelf4.FromFile.Small
import Shelf4.FromFile.Prime
import Shelf4.FromFile.PrimeRead
import Shelf4.FromFile.Pell
import Shelf4.FromFile.Code
/-
From the bytes of a file to what its page claims. The proofs stand in the folder FromFile.

The files are `starts/….json`: the start documents that `examples/run.py NAME --prepare --records FOLDER` makes of the first input of a program. checks/check.py makes them
again and compares the bytes. `FileRuns bytes o` says: the reader of ../E4/LoomE4/Decode.lean hands over a start for these bytes, and o is the outcome of its run.

    01            `sum_file`     the file has a run, and every run of it returns 5 and pays (32, 3)
    08, 10, 13    `…_file`       if a run of this file returns the yes, then the claim about the numbers in this file is true. As a statement that is no more than the claim,
                                 which is true anyway: what binds the numbers to the file is `says…` and `…_any`
                  `…_any`        the same for every file that carries the program, whatever its input, its allowance, its blanks, the order of its members and a planned
                                 interruption are, and with the profile of edition 4 as well as with one of edition 3
                  `says…`        what the file says by the rules of ../E4/LoomE4/Written.lean: this program, this input, this allowance
    03, 06        `sum_any`, `double_any`, of the same kind: a number that a run returns is the sum up to the number in the file; a yes means n = 2q
    08            `admits08`     the reader takes the file; for 10 and 13 that isn't proved, only tried
-/
