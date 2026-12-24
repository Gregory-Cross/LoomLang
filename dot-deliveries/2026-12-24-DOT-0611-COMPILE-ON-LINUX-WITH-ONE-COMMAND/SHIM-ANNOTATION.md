# Reasons for each line of the exact added headers
 
These are the byte-identical 0606 headers, not a new Win32 emulator.
Only the healthy direct Linux pipe path is used, no Windows gate,
machine-code check, PE identity, or live attestation.
 
## windows.h (45 lines)
 
|Line(s)|Reason|
|---|---|
|1–3|State experimental transport scope and descriptor meaning.|
|4–5|Prevent duplicate declarations in C includes.|
|6|intptr_t / uint32_t used by handle/byte count.|
|7|getenv for the supplied owned readiness descriptor.|
|8|strcmp, strlen, memcpy for exact bounded string transfer.|
|9|POSIX write and close on own descriptors.|
|10|errno / EINTR for interrupted syscall only.|
|11|Represent the owned OS descriptor without pointer cast ambiguity.|
|12|Use the 32-bit byte-count type required by calls.|
|13|Return boolean success/failure as C int.|
|14|Name used by optional live call; it is not enabled.|
|15|Signature used by bound child.c/live.c.|
|16–17|Document own ready-only restriction and absent live evidence.|
|18|Reject every environment-variable name except readiness.|
|19|Read the controlled local readiness value only.|
|20|Return absent when no value exists.|
|21|Find exact byte length.|
|22|Do not overflow output buffer; report larger required size.|
|23|Copy bounded NUL-terminated bytes and return copied length.|
|24|End definition.|
|25|Signature used by runtime stdout and readiness.|
|26|Overlapped/async argument is not used on blocking path.|
|27|Byte pointer required for exact count/prefix.|
|28|Initialize accepted count even on first error.|
|29–31|Explain short POSIX successful transfers and no rollback.|
|32|Finish a blocking transfer of the requested byte count.|
|33|Write exactly the remaining bytes to the provided owned fd.|
|34|Retry only interrupted syscall that reported no accepted bytes.|
|35|Fail on zero/error; preserve accepted count.|
|36|Increment by actually accepted bytes.|
|37|End loop.|
|38|Return success once requested bytes accepted.|
|39|End definition.|
|40|Close owned descriptor and report system result.|
|41|Document absence of optional Windows live channel.|
|42|Compile required optional-path function name.|
|43|Ignore arguments, return unavailable; never claim live setup.|
|44|End definition.|
|45|End include guard.|
 
## io.h (9 lines)
 
|Line(s)|Reason|
|---|---|
|1–2|Prevent repeat declarations.|
|3|FILE and POSIX fileno.|
|4|intptr_t descriptor representation.|
|5|Binary/text switch not needed on POSIX bytes.|
|6|Translate C FILE to actual fd.|
|7|Same fd is the native handle for this limited shim.|
|8|No mode switching required; return neutral success.|
|9|End include guard.|
 
No added header changes reference evaluation, arithmetic tariff,
source admission or emitter decisions. The write shim controls
physical output transfer; its error/partial-write behavior has
not been qualified as equivalent to Windows. No OS live probe.
