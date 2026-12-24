# Remaining PC checks (NOT RUN here; owner/reviewer executes)
Use a clean disposable clone at named main c6ef29ca759246421c4fe2946d47aae9620f1528, not owner's active source. Verify SHA256 patches against delivered OUTPUT_BINDINGS. In PowerShell, using the authorized Git and Python3 installation:

```powershell
git apply --check <path-to-1-tool-tests.patch>
git apply <path-to-1-tool-tests.patch>
git apply --check <path-to-2-visitor-pages.patch>
git apply <path-to-2-visitor-pages.patch>
py -3 docs/start/test_run_sheet.py
py -3 docs/start/test_fixes.py
```
Expected: both patch checks exit0, both tests success. Counts differ from Linux because POSIX signals/dirfd/ENOSPC injection skip; symlink may explicitly skip if creation privilege absent. Portable regular collision must refuse and preserve sentinel either way. Expected F1/F2/F3/F4 regression results in FIXES.log / TESTS-R2.log. Do not enable symlink policy or change system settings just for tests.

With the separately approved installed reference evaluator path:
```powershell
py -3 docs/start/run_sheet.py run docs/start/first.json ../sheet-ordinary <evaluator.exe>
py -3 docs/start/run_sheet.py check ../sheet-ordinary
py -3 docs/start/run_sheet.py check ../sheet-ordinary <evaluator.exe>
py -3 docs/start/run_sheet.py run docs/start/first.json ../sheet-linked <evaluator.exe> linked-exact
py -3 docs/start/run_sheet.py check ../sheet-linked <evaluator.exe>
```
Expect finished 0, return 7, same program fingerprint and exact bytes on repeats. Existing destination run must be No:1, original folder untouched. Check local edited record byte in a disposable copy returns No:1. Test actual Windows temporary-file sharing and process end; delayed child may survive parent (page disclaims it). For directory exchange, target created before Windows publish must be rejected by no-replace rename; exact symlink/rename behavior independently review. Test POSIX-specific low-level race counterpart only where API exists. Use disposable low-capacity volume only if owner already has one: no writes to active disks, no deliberate filling host. For E4 draft get exact sealed branch files and build separately; both observers, record all false alarms. Full visitor-page check on Windows not promised (check_pages.py Linux-only by its header). No installed or accepted run claim here.
