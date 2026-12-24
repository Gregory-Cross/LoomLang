#include TEXT
#include <stdio.h>
/* prints the rows, the arrays and the image as the C compiler has them */
static const char *s(const char *p){ return p?p:"-"; }
int main(void){ const image *m=a1_image();
 for(size_t i=0;i<m->count;++i){ const node *p=m->nodes+i; printf("%s|%s|%s|%d|%zu|%zu|%s|%zu|%zu|%zu|%zu|%zu|%zu|",s(p->occ),s(p->site),s(p->literal),(int)p->op,p->parent,p->position,s(p->definition),p->arity,p->binding,p->dest,p->binder_site,p->choice,p->alternative);
  for(size_t j=0;p->args&&j<p->arity;++j) printf("%zu ",p->args[j]);
  printf("|%zu|%d\n",m->first?m->first[i]:i,p->left||p->right||p->callee||p->formals||p->arms||p->heads); }
 printf("%s|%s|%s|%s|%zu|%zu|",m->subject,m->profile,m->definition,m->binder,m->count,m->capacity);
 for(size_t i=0;i<m->written_count;++i) printf("%zu ",m->written[i]);
 printf("|%zu|%u|",m->choice_faults,m->edition);
 for(size_t i=0;i<m->declared_count;++i) printf("%s/%s ",m->declared[i].name,m->declared[i].count); printf("|");
 for(size_t i=0;i<m->choice_count;++i) printf("%s/%s ",m->choices[i].name,m->choices[i].count); printf("|%zu %zu %zu %zu\n",m->spoiled_count,m->subject_count,m->ruled_count,m->set_count+m->position_count);
 return 0; }
