#ifndef LOOM_M2_LIVE_H
#define LOOM_M2_LIVE_H
#include "m1_runtime.h"

void live_allocated(void);
void live_freed(void);
void live_acquire(void);
void live_pool_acquire(void);
void live_release(void);
void live_backstop(void);
void live_pool_close(void);
void live_walk(size_t);
void live_snapshot(const m1_run *);
void live_stdout(size_t);
#ifdef LOOM_A1
#include <stdint.h>
void live_transport(uint64_t published, int failed);
void live_pool_release(void);
void live_inconsistent(void);
#endif
void live_send(m1_status, const m1_offer *);
#endif
