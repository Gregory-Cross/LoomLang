# What does a Loom price tell you?
 
It tells you exactly what the reference program pays in the specified work and construction units, not how many seconds your laptop will take. Two builds can charge identically while one is quicker. Work includes reference reservations; construction counts newly formed logical cells even when a host caches data. Neither equals physical RAM or an instruction count. Reading and checking a program before it starts, building and printing a detailed record, and host scheduling also take time.
 
We ran 16 families at four sizes on the old Linux evaluator and a candidate with lookup improvements. Completed comparisons returned exactly the same bytes and paid the same prices. All but one size point finished: a very wide tuple's required record crossed our 32MiB limit and was not counted as a pass.
 
Concrete examples:
- 1,024 rule alternatives, of which the last matches and 1,023 are rejected, cost just 4 work units, yet old median took 67ms, indexed candidate 35ms. Both paid the same, and recorded384,060 bytes.
- Returning a large already-admitted natural costs just 2 units; its printed result still needs more digits as it grows.
- A small shared tree can have exponentially many printed paths. At depth12 the program pays86 work and36 logical construction cells, but the detailed record is about2.08MB with16,381 projection accesses. If that tree is already part of the input, returning it costs 2 work units at every depth. There is no universal ratio of seconds per work unit.
 
These are healthy bounded Linux runs, not installed compiler numbers or speed guarantees. Short measurements fluctuate. Compare programs at equal task/output contract, and report the actual record size, host, build, grants and limits. When a resource aborts, that is incomplete, not an answer. 
