# Your first Loom document: ten common messages
This is a guide for the resolved JSON input used by the reference evaluator, not surface syntax. A tool error usually has stderr and exit 2; an ordinary result, pre-entry report or resource stop can exit 0. Look at the last record, not just the exit code. The paths below are JSON Pointers: / means one nested member, array positions begin at zero. Byte offsets refer to input bytes, not necessarily characters. The location can point just after the missing token.

All 15 distinct tool-error families in our fixed 200 ordinary mutations were tied (10 apiece). These ten are selected by breadth of first-use repairs, not a measured ranking of real people. Real examples use the same pinned Linux evaluator; the rest are tips, not changes to the code.

| If you see | Meaning and what to do |
|---|---|
| unknown member grnat at /grnat | You misspelled a named field; change grnat to grant. |
| missing member program at /program (or parameters) | Add the required member at that path, preserving the other fields; use the program or parameter list from your working example. |
| expected a natural at /grant/W | A budget must be an unquoted nonnegative whole number, for example 2000, not "2000". |
| unexpected byte at byte … (/grant/W) | A negative sign is not accepted by this reader's natural-only grammar; provide a nonnegative number. In other contexts inspect the offending byte instead of assuming it is a minus sign. |
| noncanonical natural at byte … (/grant/W) | Remove leading zeroes: write 20 rather than 020 (zero itself is 0). |
| expected ',' or '}' … (/grant/C) | The value ended and another member began without a separator. Put a comma between C and W, or close the object if it is done. |
| repeated member grant at byte … (/grant) | You have two members with the same name. Keep the intended one; the reader rejects duplicates. |
| unknown pool entry form at /pool/v2 | Use a natural number or supported descriptor, not the string "2". Compare with the corresponding pool entry in a working start. |
| literal outside the pool at d.n1 … /sites/n1/1 | The literal names a pool key not present in the pool. Check spelling of the key or define its value. |
| unknown definition dd at /program/entry | The entry names a definition absent from definitions. Correct the name to the intended existing definition. |

Other tied tool-error families in this panel: expected quote after an extra comma; unknown root site; unknown site form; unknown E3 primitive; missing parameters. Compare the tagged arrays to your working example and note that unknown root site is reported at the named missing site, not the root field that referred to it.

**Not a tool error:** unknown offered handle produces a pre-entry report (unadmitted-handle); put the offered handle in admissions or correct it. A zero work grant produces a work stop, not invalid JSON. Ordinary ignores syntactically valid selection faults; linked-exact reports visit-zero or unknown-occurrence before entry (exit 0). Fix the visit to a positive number and the site name to an actual priced occurrence. For linked-exact, a permitted never-reached visit may produce zero selected debit and final availability.

**Read the exact location:** If a launch says the key differs from batch/start at argv[1], fix your command's purchase key to the document's batch/start (plus the stated fixture/reading suffix if applicable), not the JSON program.

**If a definition has neither root nor rules:** “definition d has either a root site or a list of rules at /program/definitions/d/root and /program/definitions/d/rules”. Restore the intended root or the rule list, not both. A misspelled root may instead say “unknown site d.n9 at /program/definitions/d/sites/n9”; the wrong reference was in the root field.

### Re-run the first example
If you have already built the compatible evaluator, save [START-E3.json](START-E3.json) as start.json. Example on Linux (the executable path is your built evaluator):
```sh
./evaluator E3/SheetLocal ordinary program-stdin "$(wc -c < start.json | tr -d '[:space:]')" < start.json
```
Use the actual batch/start key for other examples. The reader takes exactly the stated byte count followed by EOF. This is a launch command, not a fresh-install recipe. The command is derived from bound driver source and was exercised via Python subprocess (not a fresh shell install); no Windows acceptance claim.
