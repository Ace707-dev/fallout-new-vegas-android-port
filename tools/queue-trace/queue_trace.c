/* New Vegas ARM64. Fixed-size flight recorder for the two cleanup lists.
 * A shared file preserves recent events even when a different thread crashes.
 * Anomaly snapshots use a nonblocking per-slot claim. No game locks are taken. */
#include "queue_trace.h"
#include <fcntl.h>
#include <sys/mman.h>
#include <time.h>
#include <unistd.h>
#include <string.h>

extern int platform_frame_count(void);
enum { CAP = 512, WINDOWS = 7 };
typedef struct {
    uint64_t seq, ns;
    uint32_t frame, native_tid, guest_tid, kind, caller, queue, slot, value;
    uint32_t active, active_n, pending, pending_n, owner, depth;
} Event;
typedef struct {
    uint64_t trigger;
    Event entries[CAP];
} Window;
typedef struct {
    uint32_t magic, version, capacity, event_size, windows, pid;
    uint64_t sequence, skipped, anomalies;
    Window window[WINDOWS];
} History;
_Static_assert(sizeof(Event) == 72, "decoder format changed");
_Static_assert(sizeof(History) == 48 + WINDOWS * (8 + 72 * CAP), "unexpected layout");

static History fallback;
static History *hist = &fallback;
static unsigned char busy[CAP], saving;
static uint32_t seen[WINDOWS];
static pthread_once_t once = PTHREAD_ONCE_INIT;
static _Thread_local uint32_t tid;

static void init_trace(void) {
    char path[1152], previous[1152];
    snprintf(path, sizeof(path), "%s/../queue-trace.bin", g_save_dir);
    snprintf(previous, sizeof(previous), "%s/../queue-trace.previous.bin", g_save_dir);
    rename(path, previous);
    int fd = open(path, O_CREAT | O_EXCL | O_RDWR | O_CLOEXEC, 0600);
    if (fd >= 0) {
        if (posix_fallocate(fd, 0, sizeof(History)) == 0) {
            void *p = mmap(NULL, sizeof(History), PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
            if (p != MAP_FAILED) hist = p;
        }
        close(fd);
    }
    hist->version = 1;
    hist->capacity = CAP;
    hist->event_size = sizeof(Event);
    hist->windows = WINDOWS;
    hist->pid = getpid();
    hist->magic = 0x3151564e;  /* NVQ1 */
    LOG("queue-trace: armed pid=%u capacity=%u output=%s", hist->pid, CAP,
        hist == &fallback ? "memory-only" : "port/queue-trace.bin");
}

static inline uint32_t observed(uint32_t a) {
    return __atomic_load_n((uint32_t *)(MEM + a), __ATOMIC_RELAXED);
}

static void snapshot(const Event *event, int category) {
    uint64_t n = __atomic_add_fetch(&hist->anomalies, 1, __ATOMIC_RELAXED);
    if (__atomic_test_and_set(&saving, __ATOMIC_ACQUIRE)) return;
    /* Preserve the first occurrence of each kind. Keep a rolling example
     * of later events at powers of two to bound overhead on repeated nulls. */
    uint32_t count = ++seen[category];
    if (count == 1 || !(count & (count - 1))) {
        Window *dst = &hist->window[count == 1 ? category : WINDOWS - 1];
        dst->trigger = 0;
        for (unsigned i = 0; i < CAP; i++) {
            Event *out = &dst->entries[i];
            out->seq = 0;
            if (__atomic_test_and_set(&busy[i], __ATOMIC_ACQUIRE)) continue;
            const Event *in = &hist->window[0].entries[i];
            if (in->seq && in->seq <= event->seq && event->seq - in->seq < CAP)
                *out = *in;
            __atomic_clear(&busy[i], __ATOMIC_RELEASE);
        }
        dst->entries[(event->seq - 1) % CAP] = *event;
        __atomic_store_n(&dst->trigger, event->seq, __ATOMIC_RELEASE);
        LOG("queue-trace: null seq=%llu frame=%u tid=%u guest=%u site=%08x queue=%08x slot=%08x active=%u pending=%u owner=%u depth=%u total=%llu",
            (unsigned long long)event->seq, event->frame, event->native_tid, event->guest_tid,
            event->caller, event->queue, event->slot, event->active_n, event->pending_n,
            event->owner, event->depth, (unsigned long long)n);
    }
    __atomic_clear(&saving, __ATOMIC_RELEASE);
}

void fnv_queue_event(CPU *cpu, uint32_t kind, uint32_t site, uint32_t queue,
                     uint32_t slot, uint32_t value) {
    pthread_once(&once, init_trace);
    if (!tid) tid = (uint32_t)gettid();
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    Event e = {0};
    e.ns = (uint64_t)ts.tv_sec * 1000000000u + ts.tv_nsec;
    e.frame = platform_frame_count();
    e.native_tid = tid;
    e.guest_tid = cpu->fs_base ? observed(cpu->fs_base + 0x24) : 0;
    e.kind = kind;
    e.caller = site;
    e.queue = queue;
    e.slot = slot;
    e.value = value;
    /* Only sample known global words. The element comes from the exact
     * translated load/store; never follow the object or a retired array. */
    e.active = observed(QT_ACTIVE + 4);
    e.active_n = observed(QT_ACTIVE + 8);
    e.pending = observed(QT_PENDING + 4);
    e.pending_n = observed(QT_PENDING + 8);
    e.owner = observed(QT_LOCK);
    e.depth = observed(QT_LOCK + 4);
    e.seq = __atomic_add_fetch(&hist->sequence, 1, __ATOMIC_RELAXED);
    unsigned i = (e.seq - 1) % CAP;
    if (!__atomic_test_and_set(&busy[i], __ATOMIC_ACQUIRE)) {
        Event *out = &hist->window[0].entries[i];
        if (out->seq < e.seq) {
            uint64_t seq = e.seq;
            e.seq = 0;
            __atomic_store_n(&out->seq, 0, __ATOMIC_RELAXED);
            __atomic_thread_fence(__ATOMIC_RELEASE);
            *out = e;
            __atomic_store_n(&out->seq, seq, __ATOMIC_RELEASE);
            e.seq = seq;
        }
        __atomic_clear(&busy[i], __ATOMIC_RELEASE);
    } else {
        __atomic_fetch_add(&hist->skipped, 1, __ATOMIC_RELAXED);
    }
    if (!value) {
        if (kind == QT_HEAD) snapshot(&e, 1);
        if (kind == QT_STORED) snapshot(&e, queue == QT_ACTIVE ? 2 : 3);
        if (kind == QT_TRANSFER) snapshot(&e, 4);
        if (kind == QT_BULK) snapshot(&e, 5);
    }
}
