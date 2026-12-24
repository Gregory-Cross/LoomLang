# Public answer runner, supplemental E3 set
This is not the exact-wire comparator. Keep the 0520 second-set folder unchanged next to this folder. It contains the documents; this folder contains the public expectations. No raw private records needed. Python 3 standard library.

From nothing (given a public-answer evaluator binary and the two delivered folders):
1. mkdir -p contrib
2. cp -R /path/to/0520/contrib/second-set /path/to/0527/contrib/second-set-public contrib/
3. cd contrib/second-set-public
4. python run.py --help
5. python run.py --description rust.json --case get-33-16 -- /path/to/loom-e3
Replace /path/to/... with the actual unpacked delivery and executable locations. On Windows copy both directories with Explorer or PowerShell Copy-Item, then run commands 3–5. Windows execution is NOT RUN.

Then omit --case, or repeat it to select several. To run the stand-in:
    python run.py --case get-33-16 -- python standin.py
To run a reference program-stdin evaluator:
    python run.py --description reference.json --case get-33-16 -- path-to-reference
It streams reference wire privately, checks the terminal public projection, and counts reached private-event lines without emitting them. Full-wire exact comparison is still separate.

rust.json describes ordinary argv additions, linked-exact additions, protocol file-one-line (one file passed last), and path mapping from one canonical JSON line to public fields. Dotted paths address nested members; list of two paths forms a pair. Reference description uses program-stdin-wire, four arguments appended and exact stdin. A new descriptor can declare additional fields (e.g. events), but mandatory ending, paid and outcome-specific fields plus linked sample cannot be omitted to get a pass. The evaluator must exit zero, have empty stderr, one canonical line, one terminal LF; no leading zero, duplicate member, extra lines or crash accepted. No shell. Temp document removed. Timeout and stream limit incomplete, not equal. Use external OS memory cap; actual Linux checks used 4GiB, one process at a time. Defaults 20 seconds, 128 MiB, override --timeout and --max-bytes; reference large cases may need 60s. 

PUBLIC MATCH (partial fields) means all declared comparable fields agreed, required fields present, and explicitly lists not_said (e.g. Rust does not emit event count). It is not full agreement. Exit0 if all selected cases are public matches; inspect equal/not_said per field. DIFFERENT and INCOMPLETE or INVALID exit1. Neither should be interpreted as full-wire conformance. The stand-in is an independent bounded page-derived subset evaluator; unsupported starts exit3, not a pass. Rust actual NOT RUN.
--documents may override the sibling documents directory when testing an uninstalled packet.

## Exact public schema (Rust example)
For get-33-16 ordinary the one line is:
    {"end":"returned","paid":{"construction":0,"work":10},"result":116}
Use the exact ending strings **returned**, **failed**, **cut**, **interrupted**, **pre-entry**. The first four require paid; returned requires result, failed requires failure, cut/interrupted require stop. Pre-entry requires report and not a paid run. Linked-exact entered runs also require selected_debit and available, each [work,construction]; ordinary has neither. A different credible evaluator may use a description file with different field paths; the normalized ending strings stay the same. Event count, if declared, is the number of reached priced events, not only commits. Do not declare it if the evaluator does not say it. A malformed ending is an invalid answer, not a semantic difference or success.
