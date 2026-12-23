/* A stand-in for the Windows header, for a harness on Linux. */
#ifndef STUB_IO_H
#define STUB_IO_H
#include <stdio.h>
#define _O_BINARY 0
static inline int _setmode(int f,int m) { (void)f; (void)m; return 0; }
#define _fileno fileno
#endif
