# Ten mishaps and ten faults of the second reader: the answers before the first run

Frozen 2026-12-24T07:59:33Z. SHA-256: `cb26fe4a94eb321b7763319d528aadcb6d446ca5f0246ff20b77f0124bb43a65` mishaps.py, `b70e421da541a3d40f4204ebe6165889755e28eb201f3287bffa76c1b11d5948` goes.go. None of them had run.

**Mishaps** (exit of `run`; of `check`; of `check` with the program)

| | Mishap | The right answer |
|---|---|---|
| 1 | a stack of 8 KB for tool and evaluator | no yes: not 0, and no folder that checks as finished |
| 2 | a real Go program overflows its stack | 3 3 3 |
| 3 | a real Go program deadlocks | 3 3 3 |
| 4 | a real Go program writes one map from several threads | 3 3 3 |
| 5 | a real Go program is ended by SIGQUIT (Go then ends with exit 2 and its own words) | 3 3 3. **I expect the tool to fail this one** with 2: `SIGQUIT: quit` isn't in its list |
| 6 | six runs into one folder at the same time | one 0, five 1, and the folder checks as finished |
| 7 | the disk is full while the record is saved | 1, and the check of what is left 1 |
| 8 | the temporary disk is full while the program writes | no yes |
| 9 | PROGRAM is a link that names another build at the check | 0 0, and ANOTHER is said |
| 10 | a folder whose name begins with a minus sign | 0 0 0 |

**Faults planted in the tool.** Right would be: each seen by `test_run_sheet.py`. I expect 2 to 7 not to be seen.

1. Only the program is ended at a limit, not its children. 2. The check runs again always with `ordinary`. 3. `run` runs always with `ordinary`, but the sheet says what was asked. 4. The `sheet` line shows another fingerprint. 5. The `program` line shows another fingerprint. 6. The check always says ANOTHER program. 7. `No:` ends with exit 0. 8. One right label is enough for a line. 9. A stop nobody asked for passes. 10. A `.cmd` file is taken as a program.
