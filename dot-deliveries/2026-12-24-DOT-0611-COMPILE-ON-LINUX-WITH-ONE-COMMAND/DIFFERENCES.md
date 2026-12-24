# Windows recipe vs Linux development wrapper (frozen)
 
|Part|Bound Windows recipe|Linux experiment|What this changes|
|---|---|---|---|
|C source|a1_bundle seven units, production mode|exact same unmodified emitted bytes|same intended logical source/record generation, not proof of native equivalence|
|C compiler|pinned GCC path/digest, Windows PE|locally selected GCC, version>=8 wrapper support only; tested14.2|native implementation and ABI not qualified|
|Flags|-std=c11 -O0 -fno-inline -fno-lto -Wall -Wextra -Werror|same, plus POSIX feature macro and -fstack-usage diagnostic|POSIX declarations; stack report only; no Windows frame equivalence|
|Header windows.h|GetEnvironmentVariableA, WriteFile, CloseHandle, SetNamedPipeHandleState|bound 0606 POSIX fd pipe shim, readiness variable only, blocking writes; optional live disabled|healthy byte transport intended; error/cut/short-write and physical liveness not certified|
|Header io.h|_fileno, _get_osfhandle, _setmode binary|fd and byte-native POSIX stream|binary pipe framing; no CRT mode change|
|Offer|Windows launcher measured plan at gate, full subject and wire|exact a1_emit.prepare subject and offer, child's own ready pipe; no gate|logical input framing intact; no attestation of execution or identity|
|Stack/frame|Windows checked image and provisional D64/frame/PE gate|same emitter default D, Linux stack only, no machine-code verification|host stack/ABI limit distinct from language allowance|
|Reference|Windows pinned regular/probe, locked marker counts|new exact regular source projection with bound new counts and hashes, OCaml4.14 compat or newer|regular semantics intended; no probe/instrumentation or Windows pin qualification|
|Run limits|build/launcher cap and Windows resource policies|4GiB VAS per child,60s,2GiB byte stream,8MiB max line,1MiB stderr, shared lock|limits set by experiment, not edition; incomplete, not a yes/no meaning|
|Exits|E4-e/f recognized refusal/projection/host stop|preserve exit and exact byte prefix, separate result/report/refusal/incomplete/difference|wrapper claims less: any stop is incomplete, zero compare never match|
|Qualification|machine code, plan, PE loader, live evidence|NONE; explicit NOT RUN every output|no production/installed claim or substitute approval|

## Added headers and reason

Exact bound 0606 linux-shim/windows.h and io.h copied unchanged.
windows.h includes stdint/stdlib/string/unistd/errno for fd type,
own readiness environment variable and byte writes. HANDLE=intptr_t,
DWORD=uint32_t, BOOL=int match used field widths at this boundary.
Only LOOM_M1_READY may be read; return0 for optional live channel.
WriteFile loops across successful blocking POSIX short transfers;
EINTR only is retried, actual error returns accepted prefix.
CloseHandle closes owned descriptor. SetNamedPipeHandleState
returns false and is not reached without optional live channel.
io.h includes stdio/stdint, _O_BINARY=0 because Linux pipes already
bytes, fileno and fd identity, _setmode no-op (binary transport).
No broader Win32 implementation or system gate. The physical
transport adaptation does not certify behavior for injected failed
writes or storage faults; those are not part of this healthy panel.
