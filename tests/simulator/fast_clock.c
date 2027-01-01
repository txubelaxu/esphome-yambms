// [Etxea] A clock that does not wait, for the ESPHome programs of the `host` platform
//
// The simulator of YamBMS runs in real time: its timers use the clock of the computer, and between two passes
// of its loop it sleeps. More than 99% of a run is that sleep. Loaded with LD_PRELOAD, this gives the program a
// clock of its own: a sleep returns at once and moves that clock forward by the time asked for. The program
// sees the same seconds and the same order of events, so a run of one hour takes some seconds.
//
//   cc -O2 -shared -fPIC -o fast_clock.so tests/simulator/fast_clock.c
//   LD_PRELOAD=$PWD/fast_clock.so FAST_CLOCK_START=1800000000 FAST_CLOCK_SEED=1 path/to/program > run.log
//
// FAST_CLOCK_START : (s, Unix time) date at which the program starts. Without it, the real one.
// FAST_CLOCK_SEED  : ESPHome starts each `interval` at a random moment of its period, so two runs are never
//                    the same. With a seed, /dev/urandom gives the numbers of that seed: the same seed and the
//                    same start give the same log, byte for byte, and another seed is another possible run.
// Only for programs with one thread that talk to nobody: what comes through a socket is still read, but the
// other side lives in real time.
#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <poll.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/select.h>
#include <sys/syscall.h>
#include <sys/time.h>
#include <time.h>
#include <unistd.h>

#define NS 1000000000LL
static int64_t start_real, start_mono, elapsed;   // (ns)
static int ready;

static void setup(void) {
  if (ready) return;
  struct timespec real, mono;
  syscall(SYS_clock_gettime, CLOCK_REALTIME, &real);
  syscall(SYS_clock_gettime, CLOCK_MONOTONIC, &mono);
  const char *start = getenv("FAST_CLOCK_START");
  start_real = start ? atoll(start) * NS : real.tv_sec * NS + real.tv_nsec;
  start_mono = start ? 1000 * NS : mono.tv_sec * NS + mono.tv_nsec;
  ready = 1;
}
// Reading the clock takes 1 us: a loop that waits by reading it also ends
static int64_t now(int64_t start) { setup(); elapsed += 1000; return start + elapsed; }
static void pass(int64_t ns) { setup(); if (ns > 0) elapsed += ns; }

int clock_gettime(clockid_t id, struct timespec *ts) {
  if (id == CLOCK_PROCESS_CPUTIME_ID || id == CLOCK_THREAD_CPUTIME_ID) return (int) syscall(SYS_clock_gettime, id, ts);
  const int64_t t = now((id == CLOCK_REALTIME || id == CLOCK_REALTIME_COARSE) ? start_real : start_mono);
  ts->tv_sec = t / NS; ts->tv_nsec = t % NS;
  return 0;
}
int gettimeofday(struct timeval *tv, void *tz) {
  (void) tz;
  const int64_t t = now(start_real);
  tv->tv_sec = t / NS; tv->tv_usec = (t % NS) / 1000;
  return 0;
}
time_t time(time_t *out) {
  const time_t t = now(start_real) / NS;
  if (out) *out = t;
  return t;
}
int nanosleep(const struct timespec *req, struct timespec *rem) {
  pass(req->tv_sec * NS + req->tv_nsec);
  if (rem) rem->tv_sec = rem->tv_nsec = 0;
  return 0;
}
int clock_nanosleep(clockid_t id, int flags, const struct timespec *req, struct timespec *rem) {
  int64_t ns = req->tv_sec * NS + req->tv_nsec;
  if (flags & TIMER_ABSTIME) ns -= now(id == CLOCK_REALTIME ? start_real : start_mono);
  pass(ns);
  if (rem) rem->tv_sec = rem->tv_nsec = 0;
  return 0;
}
int usleep(useconds_t us) { pass(us * 1000LL); return 0; }
unsigned int sleep(unsigned int s) { pass(s * NS); return 0; }

// What is ready is served. If nothing is, the wait is over at once and its time has passed
int select(int n, fd_set *r, fd_set *w, fd_set *e, struct timeval *timeout) {
  if (timeout == NULL) return (int) syscall(SYS_pselect6, n, r, w, e, NULL, NULL);
  struct timespec zero = {0, 0};
  const int got = (int) syscall(SYS_pselect6, n, r, w, e, &zero, NULL);
  if (got != 0) return got;
  pass(timeout->tv_sec * NS + timeout->tv_usec * 1000LL);
  timeout->tv_sec = timeout->tv_usec = 0;
  return 0;
}
int poll(struct pollfd *fds, nfds_t n, int timeout_ms) {
  if (timeout_ms < 0) return (int) syscall(SYS_ppoll, fds, n, NULL, NULL, 0);
  struct timespec zero = {0, 0};
  const int got = (int) syscall(SYS_ppoll, fds, n, &zero, NULL, 0);
  if (got != 0) return got;
  pass(timeout_ms * 1000000LL);
  return 0;
}

// The random numbers of the seed, if there is one
static FILE *seeded(const char *path) {
  const char *seed = getenv("FAST_CLOCK_SEED");
  if (seed == NULL || strcmp(path, "/dev/urandom") != 0) return NULL;
  static unsigned char bytes[4096];
  static uint64_t state;
  if (state == 0) state = 0x9e3779b97f4a7c15ULL * (strtoull(seed, NULL, 10) + 1);
  for (size_t i = 0; i < sizeof(bytes); i++) {
    state ^= state << 13; state ^= state >> 7; state ^= state << 17;   // xorshift64
    bytes[i] = (unsigned char) (state >> 32);
  }
  return fmemopen(bytes, sizeof(bytes), "r");
}
FILE *fopen(const char *path, const char *mode) {
  static FILE *(*real)(const char *, const char *);
  if (!real) real = (FILE *(*)(const char *, const char *)) dlsym(RTLD_NEXT, "fopen");
  FILE *file = seeded(path);
  return file ? file : real(path, mode);
}
FILE *fopen64(const char *path, const char *mode) {
  static FILE *(*real)(const char *, const char *);
  if (!real) real = (FILE *(*)(const char *, const char *)) dlsym(RTLD_NEXT, "fopen64");
  FILE *file = seeded(path);
  return file ? file : real(path, mode);
}
