/* The sentences about C. This file stands in the place of the runtime: each function writes down that it was called and with what, and gives the
   next answer of a list. So every way through the text's body can be gone, also those that no run takes.
   An answer: 0 false, 1 true, and for a false one also f (sets fault), t (sets transport_stop), s (sets resource). */
#include "a1.h"
#include <string.h>
static const char *next;
static int wrong;
static bool answer(run *r) {
    char c=*next?*next++:'?';
    if (c=='?') wrong=1;
    if (c=='f') r->fault="f"; else if (c=='t') r->transport_stop=true; else if (c=='s') r->resource="s";
    return c=='1';
}
static activation *frame;
static void saw(activation *f) { if (!frame) frame=f; else if (f!=frame) wrong=1; }
bool a1_step(run *r,activation *f,size_t i) { if (!frame) for (size_t j=0;j<CELLS;++j) if (f->cells[j].box || f->cells[j].index || f->cells[j].gen) wrong=1; saw(f); if (f->number || f->caller || f->bound) wrong=1; printf("step %zu;",i); return answer(r); }
bool a1_release(run *r,activation *f,size_t i,bool cleanup) { saw(f); if (i==SIZE_MAX) printf("%s;",cleanup?"tidy":"give"); else printf("%s %zu;",cleanup?"clean":"release",i); return answer(r); }
bool a1_move(run *r,activation *f,size_t i) { saw(f); printf("move %zu;",i); return answer(r); }
bool a1_project(run *r) { printf("project;"); return answer(r); }
void a1_abandon(run *r,activation *f) { (void)r; saw(f); printf("abandon;"); }
int main(void) {
    static char line[4096];
    while (fgets(line,sizeof line,stdin)) {
        line[strcspn(line,"\n")]=0;
        run r={.im=a1_image()}; next=line; frame=NULL; wrong=0;
        m1_status s=a1_root(&r);
        printf("-> %s%s%s\n",s==M1_DONE?"done":s==M1_INCOMPLETE?"incomplete":s==M1_INVALID?"invalid":"other",*next?" LEFT":"",wrong?" WRONG":"");
    }
    return 0;
}
