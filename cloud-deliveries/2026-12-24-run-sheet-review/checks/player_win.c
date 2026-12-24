/* A Windows stand-in for the evaluator: reads the start, writes the file %REC% byte for byte. MODE: text (CR LF line ends), crash, child. */
#include <windows.h>
#include <stdio.h>
#include <fcntl.h>
#include <io.h>
int wmain(int c, wchar_t **v) {
  static char b[1 << 16]; size_t n; const char *m = getenv("MODE"); FILE *f = _wfopen(_wgetenv(L"REC"), L"rb");
  _setmode(0, _O_BINARY); if (!m || strcmp(m, "text")) _setmode(1, _O_BINARY);
  while (fread(b, 1, sizeof b, stdin)) ;
  while ((n = fread(b, 1, sizeof b, f))) fwrite(b, 1, n, stdout);
  fflush(stdout);
  if (m && !strcmp(m, "crash")) *(volatile int *)0 = 1;
  if (m && !strcmp(m, "child")) { STARTUPINFOW s = {sizeof s}; PROCESS_INFORMATION p; wchar_t q[] = L"cmd /c ping -n 3 127.0.0.1 & echo late"; CreateProcessW(0, q, 0, 0, TRUE, 0, 0, 0, &s, &p); }
  return 0;
}
