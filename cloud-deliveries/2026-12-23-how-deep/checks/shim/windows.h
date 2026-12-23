/* Smallest stand-in for the Windows names that the runtime and child.c use. Linux only. Not part of Loom. */
#ifndef SHIM_WINDOWS_H
#define SHIM_WINDOWS_H
#include <stdint.h>
#include <stddef.h>
typedef void *HANDLE;
typedef uint32_t DWORD;   /* 32 bits, as on Windows. Not `unsigned long`, which has 64 on Linux */
typedef int BOOL;
#define TRUE 1
#define FALSE 0
#define PIPE_NOWAIT 1u
BOOL WriteFile(HANDLE,const void *,DWORD,DWORD *,void *);
BOOL CloseHandle(HANDLE);
BOOL SetNamedPipeHandleState(HANDLE,DWORD *,DWORD *,DWORD *);
DWORD GetEnvironmentVariableA(const char *,char *,DWORD);
#endif
