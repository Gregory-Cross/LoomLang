/* `binary` of child.c, reached by including the unchanged unit with its main renamed. */
#define main child_main
#include "child.c"
#undef main
#include "nat_driver.h"
bool t_binary(const char *width,const char *digits) { return binary(width,digits); }
