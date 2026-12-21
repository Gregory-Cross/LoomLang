# Card 0157 — separating witnesses

**SOURCE (new synthetic runs).** IDs are keys in `COMPLETION.json`; the classifications are about this finite labeled panel. “Public” below means the known completed marker count, diagnostic text and explicit exit code, not possible partial stdout bytes. Minimal IDs use fewest selected rows, then probe order and label. Where the first differing event is not the clearest difference, a second witness is shown.

| Mutated rule | Traces changed / public projections changed | Minimal full witness | Difference or stronger witness |
|---|---:|---|---|
| Marker before close | 60 / 30 | `natural.n0.close.returns` | Baseline no marker; altered returns marker 0 then normal close throws. `natural.n1.close.returns` gives a misleading positive marker. |
| Swallow explicit flush error | 30 / 30 | `natural.n0.flush.returns` | Baseline primary `E_FLUSH`; altered continues to normal close and marker, with no diagnostic. In `natural.n1.flush.returns`, altered requests exit 0. The scenario stipulates the later normal close returns, not that a real device would recover. |
| Replace initial error on cleanup | 60 / 60 | `natural.n0.close.suppresses` | Primary `E_CLOSE` versus replacement `E_CLEANUP_CLOSE`; baseline preserves two distinct event positions and never reports the cleanup error as the result. |
| Treat zero selected as success | 5 / 5 | `natural.n0.none.NA` | Same marker 0, exit 2 versus 0. |
| Increment before write | 120 / 0 | `natural.n1.close.returns` | Relative order changes before first write. In `natural.n1.write.r1.returns`, count before first fault is 0 versus 1 although neither returns a marker and both report the same error and exit. |
| Convert failed marker to success | 15 / 15 | `natural.n0.marker.NA` | Both select 2 on zero rows, but the changed rule suppresses `ERROR E_MARKER`. On `natural.n1.marker.NA` it also requests exit 0 instead of 2 despite no known returned marker. |
| Omit saved backtrace path | 120 / 0 | `natural.n0.close.returns` | Original message and exit survive. Capture and explicit restoration are absent; an observer needs an actual frame/site witness rather than status and message. |

## Baseline contrasts

- **SOURCE (synthetic):** `natural.n1.marker.NA` differs from `reader.n1.marker.NA` in the request cleanup boundary. Natural attempts the marker and then runs the explicit input finalizer; reader reaches the marker only after the request wrapper is assumed cleaned up and has returned.
- **SOURCE (synthetic):** `natural.n0.open-answer.NA` acquires the request input but not the answer channel. Input finalization is reached; answer `close_out_noerr` is not. `natural.n0.open-request.NA` reaches neither input finalization nor answer open.
- **SOURCE (synthetic):** `checker.n2.answer.r2.suppresses` counts one successful write, attempts to compute row 2, and raises before row 2's write. By contrast, `checker.n3.write.r2.suppresses` attempts its row-2 write and likewise counts only one; no statement about the physical answer prefix follows.
- **INFERENCE:** Successful output-only evidence can't discriminate between order changes that become visible only after a fault. To distinguish early count increment, observe count before/after the failed write; to distinguish saved-backtrace policy, inspect the modeled throw/rethrow edges or an actual backtrace under a separately approved native test. The experiment here provides only the model evidence.
