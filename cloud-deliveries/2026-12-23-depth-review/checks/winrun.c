/* Reviewer's starter for a Windows image: two inherited pipes as the launcher gives them, the standard streams as they are.
   winrun IMAGE     prints the live record on standard error, after "LIVE ", and ends with the image's exit code. */
#include <windows.h>
#include <stdio.h>
int main(int argc,char **argv) {
    SECURITY_ATTRIBUTES s={sizeof s,NULL,TRUE};
    HANDLE r,w,lr,lw; char text[32];
    if (argc!=2 || !CreatePipe(&r,&w,&s,0) || !CreatePipe(&lr,&lw,&s,65536)) return 90;
    snprintf(text,sizeof text,"%llu",(unsigned long long)(ULONG_PTR)w); SetEnvironmentVariableA("LOOM_M1_READY",text);
    snprintf(text,sizeof text,"%llu",(unsigned long long)(ULONG_PTR)lw); SetEnvironmentVariableA("LOOM_M2_LIVE",text);
    SetEnvironmentVariableA("LOOM_M2_CHALLENGE","cccccccccccccccccccccccccccccccc");
    STARTUPINFOA i={.cb=sizeof i}; PROCESS_INFORMATION p;
    if (!CreateProcessA(NULL,argv[1],NULL,NULL,TRUE,0,NULL,NULL,&i,&p)) return 91;
    CloseHandle(w); CloseHandle(lw);
    WaitForSingleObject(p.hProcess,INFINITE);
    DWORD code=92,n=0; char live[8192];
    GetExitCodeProcess(p.hProcess,&code);
    if (ReadFile(lr,live,sizeof live-1,&n,NULL)) { live[n]=0; fprintf(stderr,"LIVE %s",live); }
    return (int)code;
}
