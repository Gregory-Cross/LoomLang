#ifndef CH_STDDEF
#define CH_STDDEF
typedef unsigned long size_t; typedef long ptrdiff_t; typedef unsigned int wchar_t; typedef long max_align_t;
#undef NULL
#define NULL ((void*)0)
#define offsetof(t,m) __builtin_offsetof(t,m)
#endif
