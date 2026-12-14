// Standalone ARM64 regression test. Link with runtime/heap.c and --gc-sections.
// Use the actual registry, shim stack convention, and guest heap from the port.
#include <cassert>
#include <sys/mman.h>
#include <thread>
#include <atomic>
#include "d3d9_bridge.cpp"
#undef main

uint8_t *MEM;
int g_log_level = 1;
void rt_fatal(const char *fmt, ...) { fprintf(stderr, "fatal: %s\n", fmt); abort(); }
SDL_threadID SDL_ThreadID() { return (SDL_threadID)pthread_self(); }
void bc_forget(void *) {}

struct Buffer final : IUnknown {
    int refs = 1, releases = 0;
    HRESULT QueryInterface(REFIID, void **) override { return E_NOINTERFACE; }
    ULONG AddRef() override { assert(refs > 0); return ++refs; }
    ULONG Release() override { assert(refs > 0); ++releases; return --refs; }
};

static uint32_t invoke(ShimFn fn, uint32_t guest, uint32_t sp = 0x10000) {
    CPU cpu = {};
    cpu.r[4] = sp;
    cpu.fs_base = 0x18000;
    M32(sp) = 0x00e94f09;
    M32(sp + 4) = guest;
    fn(&cpu);
    assert(cpu.r[4] == sp + 8);
    return cpu.r[0];
}

int main() {
    MEM = (uint8_t *)mmap(nullptr, 1ull << 32, PROT_READ | PROT_WRITE,
                          MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0);
    assert(MEM != MAP_FAILED);
    M32(0x18024) = 260;
    constexpr int vb = IFACE_IDirect3DVertexBuffer9;
    constexpr int ib = IFACE_IDirect3DIndexBuffer9;
    g_ifaces[vb] = {"IDirect3DVertexBuffer9", 0x201937e0};
    g_ifaces[ib] = {"IDirect3DIndexBuffer9", 0x20193820};
    Buffer a, b;
    auto old = com_wrap(&a, vb);
    assert(com_wrap(&a, vb) == old);
    const uint32_t id = M32(old + 4);
    assert(invoke(com_AddRef, old) == 2);
    assert(invoke(com_Release, old) == 1 && com_host(old) == &a);
    assert(invoke(com_Release, old) == 0 && g_free_ids.size() == 1);
    assert(invoke(com_Release, old) == 0 && a.releases == 2);
    auto current = com_wrap(&b, vb);
    assert(current != old && M32(current + 4) == id && M32(current + 12) == 2);
    assert(invoke(com_Release, old) == 0 && invoke(com_AddRef, old) == 0);
    assert(!com_host(old) && com_host(current) == &b);
    // Even a copied current generation must fail the owner comparison.
    M32(old + 12) = 2;
    assert(invoke(com_Release, old) == 0 && b.releases == 0 && b.refs == 1);
    assert(g_free_ids.empty() && g_host_to_id.at(&b) == id);
    for (uint32_t off : {0u, 4u, 8u, 12u}) {
        M32(current + off) ^= 0x80000000u;
        assert(invoke(com_Release, current) == 0 && b.releases == 0);
        M32(current + off) ^= 0x80000000u;
    }
    assert(invoke(com_Release, 0) == 0 && invoke(com_Release, 0xffffffff) == 0);
    assert(invoke(com_Release, current) == 0 && b.releases == 1);
    assert(g_free_ids.size() == 1 && g_host_to_id.empty());
    puts("PASS stale ID, duplicate Release, AddRef, identity, damaged headers, guest stack");
    g_log_level = 0;
    Buffer reused;
    auto before = com_wrap(&reused, vb);
    auto after = com_wrap(&reused, ib);
    assert(before != after && !com_host(before) && com_host(after) == &reused);
    assert(invoke(com_Release, before) == 0 && reused.releases == 0);
    assert(invoke(com_Release, after) == 0 && reused.releases == 1);
    for (size_t i = 0; i < 2 * kRetiredBuffers; i++) {
        Buffer tmp;
        auto g = com_wrap(&tmp, vb);
        assert(invoke(com_Release, g) == 0 && tmp.releases == 1);
        assert(g_free_ids.size() == 1 && g_host_to_id.empty());
    }
    puts("PASS interface change and 8192 bounded wrapper retirements");
    for (int i = 0; i < 100; i++) {
        Buffer tmp;
        auto g = com_wrap(&tmp, vb);
        std::atomic<int> ready{0};
        auto drop = [&](uint32_t sp) {
            ++ready;
            while (ready.load() < 2) std::this_thread::yield();
            assert(invoke(com_Release, g, sp) == 0);
        };
        std::thread other(drop, 0x11000);
        drop(0x12000);
        other.join();
        assert(tmp.releases == 1 && g_free_ids.size() == 1 && g_host_to_id.empty());
    }
    puts("PASS 100 simultaneous duplicate releases with a single native release each");
}
