# What can go wrong when right changes are joined

Written 2026-12-25T03:05:52Z, before the folder of the whole list was opened. I had seen only the
subject lines of its commits. All of this is INFERENCE; the last column says how I shall look.

| # | What can go wrong | How I look |
|---|---|---|
| 1 | **A lost hunk.** Two deliveries change one file; the joined text keeps one side, or keeps both in the wrong order. Every patch still applies. | Rebuild each delivery's own end state, compare every file with the joined end state, and account for each line that differs. |
| 2 | **A clean merge with a wrong meaning.** The hunks don't touch, but one renames, moves or narrows what the other uses: an option, a function, a message, a file name. | Read each file that two deliveries touch, whole. |
| 3 | **An idle test.** One delivery's test plants a fault by replacing a text; another delivery changes that text; the fault is no longer planted and the test still says yes. | Plant faults of my own; look for replacements that don't insist on a match. |
| 4 | **Numbers.** Counts of tests, files, theorems and pages, line numbers, sizes and hashes, each true for its own delivery, false for the sum. | Recompute every number and every hash that a changed page or script states. |
| 5 | **Pages that contradict each other.** One says "not proved", "not in this repository", "to come"; another delivery has just made it so. | Read all pages as a stranger, on the end state only. |
| 6 | **Order.** A step needs something that comes later, so a state in the middle is broken; or the list works only in one order or only with all nine yes. | Apply step by step; look at the states in the middle, not only at the last. |
| 7 | **The installer itself.** It writes in part and stops, runs twice, converts line ends, ignores a dirty tree, or reports success without looking at the result. | Run it on a dirty tree, on another commit, twice, with a damaged patch. |
| 8 | **Frozen bytes.** A helpful mend touches a frozen page, or a line-end rule changes it at checkout. | Hash the frozen files with my own commands, before and after, from the Git objects and from the disk. |
| 9 | **Approval that travels.** A review was of version one, the list carries version two; or a mend by the joiner was read by nobody. | List the bytes that no delivery contains, and read them. |
| 10 | **The checker checked by itself.** Two patches to the check of proofs, each safe, together open a hole: one adds a place to look, the other an exception. | Read the two together; try to get a yes for a false proof. |
| 11 | **Widened trust.** A tool now runs or reads what an outsider gives it, because one delivery supplies the tool and another the invitation. | Ask of each invitation: whose code runs here? |
| 12 | **Another computer.** It was tried on Linux; the PC has PowerShell 5.1, CRLF, code page 1252, short paths, 6 GB free, another Python. | Read each command as Windows would; look for long paths, `&&`, `/tmp`, encodings, redirection to UTF-16. |
| 13 | **Too much at once.** Parts that each fit in memory don't fit together; a build tool starts as many jobs as there are processors. | Measure the peak of each kept test; look for parallel jobs. |
| 14 | **No way back.** The way back is described for one step and not for a stop in the middle, or loses the owner's own changes. | Follow it literally, from the end and from the middle. |
| 15 | **A yes to words that have since changed.** The owner approved nine texts; the patch carries other bytes. | Compare each approved text with what is applied. |
