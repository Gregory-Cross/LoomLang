/* Stand-in for <io.h> and the names of <stdio.h>/<fcntl.h> with an underscore. */
#ifndef SHIM_IO_H
#define SHIM_IO_H
#include <stdint.h>
#include <stdio.h>
int fileno(FILE *);
#define _O_BINARY 0x8000
#define _fileno fileno
#define _get_osfhandle(fd) ((intptr_t)(fd))
int _setmode(int,int);
#endif
