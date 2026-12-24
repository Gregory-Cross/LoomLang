/* The columns that a choice uses, its arms, and the places for running subjects, as the compiler has them. */
#include <stdio.h>
#include TEXT
int main(void) {
    for (size_t i=0;i<program.count;++i) {
        const node *p=program.nodes+i;
        printf("%zu|%d|%zu|%zu|%zu|%zu|",i,p->op==ANALYSIS,p->arity,p->dest,p->choice,p->alternative);
        for (size_t j=0;j<p->arity;++j) printf("%zu ",p->args[j]);
        printf("|");
        for (size_t j=0;p->arms && j<p->alternative;++j) printf("%zu/%zu/%s ",p->arms[j].number,p->arms[j].cell,p->arms[j].name);
        printf("\n");
    }
    printf("subjects %zu %d\n",program.subject_count,program.subjects!=NULL);
}
