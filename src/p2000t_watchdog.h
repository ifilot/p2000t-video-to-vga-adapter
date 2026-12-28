/* SPDX-License-Identifier: GPL-3.0-or-later */
#ifndef P2000T_WATCHDOG_H
#define P2000T_WATCHDOG_H

#include "hardware/watchdog.h"
#include <stdbool.h>
#include <stdint.h>

/* Scratch 0 and 1 survive a watchdog reset. Leave 4..7 to the SDK and ROM.
   A failed startup enters BOOTSEL on Pico 2. A runtime timeout always retries
   the firmware first, with the original startup protection active again. */
enum {
    WATCHDOG_STARTING = 0x50325354,
    WATCHDOG_RUNNING = 0x50325254,
    WATCHDOG_TIMEOUT_MS = 8000,
    WATCHDOG_STARTUP_FRAMES = 300,
};

typedef enum {
    STAGE_STARTUP,
    STAGE_CAPTURE,
    STAGE_CALIBRATION,
    STAGE_COMMANDS,
    STAGE_STREAM,
    STAGE_DIAGNOSTICS,
    STAGE_IDLE,
    STAGE_COUNT
} p2000t_stage_t;

typedef struct {
    uint32_t previous_stage;
    uint32_t last_vga;
    uint32_t loops;
    bool runtime;
} p2000t_watchdog_t;

static inline void p2000t_stage(p2000t_stage_t stage) {
    watchdog_hw->scratch[1] = stage;
}

static inline bool p2000t_watchdog_start(p2000t_watchdog_t *state) {
    const bool expired = watchdog_enable_caused_reboot() &&
                         (watchdog_hw->reason & WATCHDOG_REASON_TIMER_BITS);
    const uint32_t marker = watchdog_hw->scratch[0];
    const uint32_t stage = watchdog_hw->scratch[1];
    if (expired && marker == WATCHDOG_RUNNING && stage < STAGE_COUNT)
        state->previous_stage = stage;
    watchdog_hw->scratch[0] = WATCHDOG_STARTING;
    p2000t_stage(STAGE_STARTUP);
#if PICO_RP2350
    if (expired && marker == WATCHDOG_STARTING)
        return false;
    watchdog_enable(WATCHDOG_TIMEOUT_MS, true);
#endif
    return true;
}

/* Called only by the foreground loop. The other core must also have
   generated a new frame. No-signal artwork counts even without a host. */
static inline void p2000t_watchdog_service(p2000t_watchdog_t *state,
                                           uint32_t vga_frames) {
    ++state->loops;
    if (!state->runtime) {
        if (vga_frames < WATCHDOG_STARTUP_FRAMES)
            return;
        state->runtime = true;
        watchdog_hw->scratch[0] = WATCHDOG_RUNNING;
#if PICO_RP2040
        watchdog_enable(WATCHDOG_TIMEOUT_MS, true);
#endif
    }
    if (vga_frames != state->last_vga) {
        state->last_vga = vga_frames;
        watchdog_update();
    }
}
#endif
