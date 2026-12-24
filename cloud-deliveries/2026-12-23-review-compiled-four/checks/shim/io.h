#ifndef SHIM_IO_H
#define SHIM_IO_H
#include <stdio.h>
#include <stdint.h>
#define _O_BINARY 0
#define _setmode(fd,m) ((void)(fd),(void)(m),0)
#define _fileno(f) ((f)==stdout?1:(f)==stdin?0:2)
#define _get_osfhandle(fd) ((intptr_t)(fd))
#endif
