/* What a program made with LOOM_NOTE has in place of a record: no line on standard output, and at the end a few lines on standard error that say how
   the run ended, with what answer and at what price. They are a claim and no record (DESIGN 4.1, 15.9). Exit 5 says that the run came to an end of
   the edition and that nothing here shows its steps; 0 stays the exit of a whole record. Only a1_runtime.c includes this file, and only for such a
   program. compiler/run-note.py reads the lines and adds what a program can't know about itself. */
/* The event that ended the run, if it wasn't paid or the schedule stopped it after its payment. */
static void a1_ended(run *r,const event *e) {
    if (e->state==PAID) return;
    r->end.site=e->i; r->end.visit=r->im->visits[e->i]; r->end.before=e->before;
    r->end.ordered=e->cause==r->o->stop_cause; /* the text itself, not its letters. `controlled` also has the limit on open calls, up to edition 3 */
    r->end.missing=e->state==WORK?e->deficit.w:e->deficit.c;
#ifdef LOOM_A4
    r->end.certified=e->certified;
#endif
}
/* False if a line could not be written. The last line is there only if all are. */
static bool a1_note(run *r,m1_status status,const char *cause) {
    bool whole=status==M1_DONE || status==M1_REPORT;
    const char *site=r->im->nodes[r->end.site].site;
    unsigned long long visit=r->end.visit;
    fputs("loom note: NOT A RECORD, a claim that nobody has checked\n",stderr);
    if (!whole) {
        if (r->stop==HOST && !r->end.ordered) fprintf(stderr,"loom note place %llu %s\n",visit,site);
        fputs("loom note ending none\n",stderr);
    } else if (status==M1_REPORT) {
        /* The program's own ground stands in the text of its report. */
        const char *own=r->im->choice_faults?strstr(r->im->report[0],"\"cause\":\""):NULL;
        if (own) fprintf(stderr,"loom note ending not-entered %.*s\n",(int)strcspn(own+9,"\""),own+9);
        else fprintf(stderr,"loom note ending not-entered %s\n",cause);
    } else {
        if (r->stop==PAID) {
            fputs("loom note ending result\nloom note answer ",stderr);
            fwrite(r->answer.data,1,r->answer.length,stderr); fputc('\n',stderr);
        } else {
            fprintf(stderr,"loom note ending %s\n",r->stop==WORK?"work":r->stop==CONSTRUCTION?"construction":r->stop==AFTER?"commit":r->end.before?"before-quote":"hold");
            fprintf(stderr,"loom note place %llu %s\n",visit,site);
            if (r->stop==WORK || r->stop==CONSTRUCTION) {
                if (r->end.certified) fputs("loom note missing null\n",stderr); else fprintf(stderr,"loom note missing %zu\n",r->end.missing);
            }
        }
        fprintf(stderr,"loom note paid %zu %zu %llu\n",r->spent.w,r->spent.c,(unsigned long long)r->prefix);
    }
    free(r->answer.data); r->answer=(line){0};
    if (!ferror(stderr)) fputs("loom note end\n",stderr);
    return !fflush(stderr) && !ferror(stderr);
}
