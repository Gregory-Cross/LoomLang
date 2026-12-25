/* The stand-in of edition 3's test set, which is frozen, with one repair: Linux may write a part of a block, for example after Ctrl-Z and fg.
   Windows writes the whole block, and the runtime takes a part for a broken stream. So WriteFile goes on here until all is written. */
#ifndef LOOM_LINUX_WRITE_H
#define LOOM_LINUX_WRITE_H
#define WriteFile write_part
#include "../m2/editions/E3/tests/linux/windows.h"
#undef WriteFile
static inline __attribute__((unused)) BOOL WriteFile(HANDLE h, const void *b, DWORD n, DWORD *sent, void *o)
{ DWORD k=0; *sent=0; do { if (!write_part(h,(const char *)b+*sent,n-*sent,&k,o)) return 0; *sent+=k; } while (k && *sent<n); return 1; }
#endif
