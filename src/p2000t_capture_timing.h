/* SPDX-License-Identifier: GPL-3.0-or-later */
#ifndef P2000T_CAPTURE_TIMING_H
#define P2000T_CAPTURE_TIMING_H

#include <stdbool.h>
#include <stdint.h>

typedef struct {
    uint64_t last_dma_us;
    uint64_t last_valid_us;
    uint32_t period_us;
    uint32_t stalled_frames;
} p2000t_capture_timing_t;

/* A single missed source frame must not erase a scan. Only credible
   completions extend the grace period. A six-tap batch can skip up to
   three source frames while its lines are being decoded. */
static inline void p2000t_record_dma(p2000t_capture_timing_t *timing,
                                     uint64_t now, bool windowed,
                                     bool stalled) {
    const uint64_t delta = now - timing->last_dma_us;
    if (timing->last_dma_us != 0) {
        timing->period_us = delta > UINT32_MAX ? UINT32_MAX : (uint32_t)delta;
        if (delta >= 19000u && delta <= (windowed ? 85000u : 21200u))
            timing->last_valid_us = now;
    }
    timing->last_dma_us = now;
    if (stalled)
        ++timing->stalled_frames;
}

static inline bool p2000t_signal_recent(uint64_t now, uint64_t valid_us) {
    /* A DMA IRQ may run between reading the clock and taking buffer_lock. */
    return valid_us != 0 && (now < valid_us || now - valid_us <= 100000u);
}
#endif
