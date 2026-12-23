/* Build as a standalone Android executable. No game data required. */
#define LB_NV_MAIN_PROFILE 1
#include "prof.c"
#include <assert.h>
#include <pthread.h>

char g_save_dir[1024] = "/dev/null";
int g_log_level = 1;
static volatile unsigned sink;

__attribute__((noinline)) void sampled_work(void) {
    for (unsigned i = 0; i < 50000000; ++i) sink += i;
}

static void *worker(void *arg) {
    (void)arg;
    sampled_work();
    return NULL;
}

int main(void) {
    pthread_t thread;
    prof_start();
    assert(g_prof_on && main_tid == gettid());
    unsigned start = g_samp_n;
    assert(!pthread_create(&thread, NULL, worker, NULL));
    assert(!pthread_join(thread, NULL));
    unsigned other = g_samp_n - start;
    start = g_samp_n;
    sampled_work();
    unsigned own = g_samp_n - start;
    assert(!timer_delete(main_timer));
    printf("worker-only interval: %u samples, main interval: %u samples\n", other, own);
    assert(other <= 2 && own >= 5);
    prof_report();
    return 0;
}
