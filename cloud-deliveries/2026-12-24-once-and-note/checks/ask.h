/* Put before every unit: counts the program's requests for storage and its writes on standard output, and refuses what the environment says. */
#ifndef ASK_H
#define ASK_H
#define _GNU_SOURCE 1
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
void *ask_malloc(size_t,const char *); void *ask_calloc(size_t,size_t,const char *); void *ask_realloc(void *,size_t,const char *); void ask_free(void *);
long ask_write(int,const void *,size_t);
size_t ask_record_bytes(void);
#define malloc(n) ask_malloc(n,__func__)
#define calloc(k,n) ask_calloc(k,n,__func__)
#define realloc(p,n) ask_realloc(p,n,__func__)
#define free(p) ask_free(p)
#define write(f,b,n) ask_write(f,b,n)
#define A1_RECORD_BYTES ask_record_bytes()
#endif
