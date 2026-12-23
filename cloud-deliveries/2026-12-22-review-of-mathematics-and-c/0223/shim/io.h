/* Review shim: text and binary mode are one on Linux. */
#ifndef SHIM_IO_H
#define SHIM_IO_H
#include <stdint.h>
#define _O_BINARY 0
#define _fileno(f) ((f)==stdin?0:(f)==stdout?1:2)
#define _setmode(f,m) ((void)(f),(void)(m),0)
#define _get_osfhandle(f) ((intptr_t)(f))
#endif
