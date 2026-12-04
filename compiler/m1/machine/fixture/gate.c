/* Trusted fixture startup. The subject is called only after the offer arrives.
 * A dedicated inherited pipe keeps the readiness marker off audited streams. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdint.h>

extern unsigned m1_program(unsigned argument);
static volatile unsigned char gate_zero[64];

void m1_fixture_entry(void)
{
    SRWLOCK local_lock;
    InitializeSRWLock(&local_lock);
    if (gate_zero[sizeof gate_zero - 1] != 0) ExitProcess(44);
    char handle_text[32];
    DWORD size = GetEnvironmentVariableA("LOOM_M1_READY", handle_text, sizeof handle_text);
    uintptr_t value = 0;
    DWORD transferred = 0;
    char offer[2] = {0};
    char output[2] = {'0', '\n'};

    if (size == 0 || size >= sizeof handle_text) ExitProcess(40);
    for (DWORD i = 0; i < size; ++i) {
        if (handle_text[i] < '0' || handle_text[i] > '9') ExitProcess(40);
        value = 10 * value + (uintptr_t)(handle_text[i] - '0');
    }
    HANDLE ready = (HANDLE)value;
    if (!WriteFile(ready, "R", 1, &transferred, NULL) || transferred != 1) ExitProcess(41);
    CloseHandle(ready);
    if (!ReadFile(GetStdHandle(STD_INPUT_HANDLE), offer, sizeof offer, &transferred, NULL)
        || transferred != 1 || offer[0] < '0' || offer[0] > '4') ExitProcess(42);

    output[0] += (char)m1_program((unsigned)(offer[0] - '0'));
    if (!WriteFile(GetStdHandle(STD_OUTPUT_HANDLE), output, sizeof output, &transferred, NULL)
        || transferred != sizeof output) ExitProcess(43);
    ExitProcess(0);
}
