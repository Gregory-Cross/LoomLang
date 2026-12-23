# Independent final newcomer simulation

I am a simulated reader, not a genuine human participant. I read only README, LINUX-QUICKSTART, B2-T03, START-E3, SHEET, QUICK-ERRORS and the linked Linux helper from the snapshot. I did not read previous findings or any unlinked source. Page reads began around 09:02:58 UTC.

| Step | Time UTC (2026-12-23; process times recorded) | Result |
|---|---|---|
| README and linked quickstart, fixtures, sheet, errors | 09:02:58–09:03:03 | Understood teaching route, read byte framing, correct changed key, E3 structure, quote and refusal rows. |
| Check tool versions, copy linked inputs/helper, clone and detach | 09:03:03–09:03:12 | Git 2.56.1, OCaml 4.14.1, GCC 14.2.0, Python 3.12.16; pinned 3240bc189346a71dad3962dae1191fb6033a4ff8 checked out. |
| Read helper, run documented build under shared lock | 09:03:12–09:03:21 | Build exit 0, source locks accepted; compatible Linux evaluator, not Windows. |
| Author changed and new documents, freeze expectations and SHA256 | 09:03:27 | EXPECTED.txt before any evaluation. |
| Helper one | 09:03:34–09:03:39 | Returns 5. |
| Standalone original B2/T03 | 09:03:39–09:03:44 | Return 5; selected debit [1,0], available [0,0]. |
| B2/T03-changed | 09:03:44–09:03:49 | Return 7; same debit/availability. |
| E3 starter | 09:03:49 | Return 0; total [2,0]. |
| Independently composed E3 MyTupleSecond | 09:03:49–09:03:55 | Return 2; selected debit [3,0], available [0,0], total [15,3]. |
| E3 MyTupleSecondShort | 09:03:55 | Work stop; zero selected debit, available [2,0]; failed get deficits [1,0], total [12,3]. |

Commands and exits are in setup.log, build.log and runs.log. All evaluation exits 0, stderr empty. Every planned observation and private committed total matched. The own example combines tuple construction and get: it is more than a parameter-return variation. The refused get paid nothing and retained the preceding committed prefix. The page suite command is optional to this simulation and was NOT RUN. No hints, blocking errors or unexplained results.

What this proved/not: The documented teaching build ran and the two tested fixed/editable first starts matched the page's claimed outcomes on this Linux environment. The E3 sheet also gave enough information to compose a new nested tuple/get document and predict its exact resource consumption and shortage. These examples do not establish universal evaluator correctness, formal proof, source-to-graph correspondence, independently bound descriptors, native-compiler agreement, or Windows installation reproducibility.

The newcomer-facing flow was usable: the file links remove any need to discover hidden JSON internals, and the explicit batch/start key and byte count prevent launch ambiguity. The only mild caveat is that tool presence and shared-lock wrappers were prearranged rather than tested on a clean machine.
