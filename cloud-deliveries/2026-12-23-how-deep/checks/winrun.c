/* Starts a compiled program on Windows with the two pipes that it asks for, and prints its live record to stderr. winrun.exe PROGRAM < offer > stream */
#include <windows.h>
#include <stdio.h>
int main(int argc,char **argv) {
    SECURITY_ATTRIBUTES a={sizeof a,NULL,TRUE};
    HANDLE rr,rw,lr,lw; char text[32],live[8192]; DWORD n=0,code=0;
    if (argc!=2 || !CreatePipe(&rr,&rw,&a,0) || !CreatePipe(&lr,&lw,&a,65536)) return 90;
    SetHandleInformation(rr,HANDLE_FLAG_INHERIT,0); SetHandleInformation(lr,HANDLE_FLAG_INHERIT,0);
    sprintf(text,"%llu",(unsigned long long)(ULONG_PTR)rw); SetEnvironmentVariableA("LOOM_M1_READY",text);
    sprintf(text,"%llu",(unsigned long long)(ULONG_PTR)lw); SetEnvironmentVariableA("LOOM_M2_LIVE",text);
    SetEnvironmentVariableA("LOOM_M2_CHALLENGE","00000000000000000000000000000000");
    STARTUPINFOA s={.cb=sizeof s,.dwFlags=STARTF_USESTDHANDLES,.hStdInput=GetStdHandle(STD_INPUT_HANDLE),.hStdOutput=GetStdHandle(STD_OUTPUT_HANDLE),.hStdError=GetStdHandle(STD_ERROR_HANDLE)};
    PROCESS_INFORMATION p;
    if (!CreateProcessA(NULL,argv[1],NULL,NULL,TRUE,0,NULL,NULL,&s,&p)) return 91;
    CloseHandle(rw); CloseHandle(lw);
    WaitForSingleObject(p.hProcess,INFINITE); GetExitCodeProcess(p.hProcess,&code);
    if (ReadFile(lr,live,sizeof live-1,&n,NULL)) { live[n]=0; fprintf(stderr,"LIVE %s",live); }
    return (int)code;
}
