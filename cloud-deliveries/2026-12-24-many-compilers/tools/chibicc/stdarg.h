#ifndef CH_ARG
#define CH_ARG
typedef struct { unsigned int gp_offset, fp_offset; void *overflow_arg_area, *reg_save_area; } __va_elem;
typedef __va_elem va_list[1];
#define va_start(ap,last) do { *(ap) = *(__va_elem *)__va_area__; } while (0)
#define va_end(ap)
#define va_copy(d,s) ((d)[0] = (s)[0])
#define __GNUC_VA_LIST 1
typedef va_list __gnuc_va_list;
#endif
