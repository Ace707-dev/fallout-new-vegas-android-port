/* Standalone ARM64 test. Pass a writable, isolated scratch directory. */
#include "queue_trace.h"
#include <assert.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>

uint8_t *MEM;
int g_log_level = 1;
char g_save_dir[1024];
int platform_frame_count(void) { return 731; }

static void *producer(void *p) {
    CPU *cpu = p;
    for (unsigned i = 0; i < 2048; i++)
        fnv_queue_event(cpu, QT_STORED, 0x868810, QT_ACTIVE, 0x23000100, 0x28000000u + 4*i);
    return NULL;
}

int main(int argc, char **argv) {
    assert(argc == 2);
    snprintf(g_save_dir, sizeof(g_save_dir), "%s/save", argv[1]);
    assert(mkdir(g_save_dir, 0700) == 0 || access(g_save_dir, F_OK) == 0);
    MEM = mmap(NULL, 0x2000000, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    assert(MEM != MAP_FAILED);
    CPU a = {0}, b = {0};
    a.fs_base = 0x10000;
    b.fs_base = 0x11000;
    M32(a.fs_base + 0x24) = 260;
    M32(b.fs_base + 0x24) = 304;
    M32(QT_LOCK) = 260;
    M32(QT_LOCK + 4) = 1;
    M32(QT_ACTIVE + 4) = 0x23000100;
    M32(QT_ACTIVE + 8) = 1;
    pthread_t other;
    assert(!pthread_create(&other, NULL, producer, &b));
    producer(&a);
    assert(!pthread_join(other, NULL));
    fnv_queue_event(&a, QT_WAIT, 1, QT_ACTIVE, 0, 0);
    fnv_queue_event(&a, QT_ACQUIRED, 1, QT_ACTIVE, 0, 0);
    fnv_queue_event(&a, QT_STORED, 0x868810, QT_ACTIVE, 0x23000100, 0);
    fnv_queue_event(&a, QT_HEAD, 0x868C7D, QT_ACTIVE, 0x23000100, 0);
    M32(QT_ACTIVE + 8) = 0;
    fnv_queue_event(&a, QT_POP, 0x868C95, QT_ACTIVE, 0, 0);
    fnv_queue_event(&a, QT_UNLOCK, 1, QT_ACTIVE, 0, 0);
    M32(QT_LOCK) = M32(QT_LOCK + 4) = 0;
    fnv_queue_event(&a, QT_UNLOCKED, 1, QT_ACTIVE, 0, 0);
    fnv_queue_event(&a, QT_STORED, 0x86882B, QT_PENDING, 0x23000200, 0);
    fnv_queue_event(&a, QT_TRANSFER, 0x869541, QT_ACTIVE, 0x23000200, 0);
    fnv_queue_event(&a, QT_BULK, 0x86908B, QT_ACTIVE, 0x23000100, 0);
    producer(&b);
    _exit(0); /* no cleanup or final flush */
}
