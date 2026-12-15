#pragma once
#include "rt.h"

enum {
    QT_ACTIVE = 0x11DE924u, QT_PENDING = 0x11DE898u, QT_LOCK = 0x11DE8E0u,
    QT_WAIT = 1, QT_ACQUIRED, QT_UNLOCK, QT_UNLOCKED, QT_PUSH, QT_RESERVED,
    QT_STORED, QT_TRANSFER, QT_HEAD, QT_POP, QT_BULK, QT_CLEAR, QT_CLEARED
};

void fnv_queue_event(CPU *cpu, uint32_t kind, uint32_t site, uint32_t queue,
                     uint32_t slot, uint32_t value);

static inline int fnv_traced_queue(uint32_t q) {
    return q == QT_ACTIVE || q == QT_PENDING;
}
