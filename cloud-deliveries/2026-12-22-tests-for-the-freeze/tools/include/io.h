/* Linux has no text mode, so _setmode does nothing. */
#ifndef LINUX_IO_H
#define LINUX_IO_H
#include <stdint.h>
#include <stdio.h>
extern int fileno(FILE *);
#define _O_BINARY 0
#define _setmode(f,m) ((void)(f),(void)(m),0)
#define _fileno fileno
#define _get_osfhandle(f) ((intptr_t)(f))
#endif
