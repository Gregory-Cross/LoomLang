#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <signal.h>
#include <errno.h>
int main(void){
 const char *mode=getenv("MODE"), *path=getenv("OUTFILE");
 if(!mode)mode="";
 if(!strcmp(mode,"unread")){}else if(!strcmp(mode,"seek"))lseek(0,0,SEEK_END);else{char b[4096];while(read(0,b,sizeof b)>0){}}
 if(!strcmp(mode,"signal"))raise(SIGTERM);
 if(!strcmp(mode,"sleep"))sleep(2);
 if(!strcmp(mode,"child")){pid_t child=fork();if(child==0){sleep(2);_exit(0);} }
 if(!strcmp(mode,"stderr"))fputs("complaint\n",stderr);
 if(!strcmp(mode,"refuse")){fputs("document refused\n",stderr);return 2;}
 if(!strcmp(mode,"fatal")){fputs("Fatal error: exception bogus\n",stderr);return 2;}
 if(!strcmp(mode,"space")){fputs("No space left on device\n",stderr);return 2;}
 if(!strcmp(mode,"flood")){for(int i=0;i<100;i++)fputs("012345678901234567890123456789",stdout);return 0;}
 if(path){FILE*f=fopen(path,"rb");if(!f)return 4;int c;while((c=fgetc(f))!=EOF)putchar(c);fclose(f);}
 return !strcmp(mode,"badexit")?2:0;
}
