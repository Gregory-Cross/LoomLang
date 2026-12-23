#pragma once
#include <unistd.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdint.h>
int fileno(FILE*);
#ifndef _O_BINARY
#define _O_BINARY 0
#endif
#define _fileno fileno
#define _setmode(fd,mode) ((void)(fd),(void)(mode),0)
#define _get_osfhandle(fd) ((intptr_t)(fd))
