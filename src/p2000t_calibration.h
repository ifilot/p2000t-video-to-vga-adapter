/* SPDX-License-Identifier: GPL-3.0-or-later */
#ifndef P2000T_CALIBRATION_H
#define P2000T_CALIBRATION_H

#include "p2000t_control_protocol.h"
#include <stdint.h>

enum {
    CAL_LINES = 240,
    CAL_WORDS_PER_LINE = 60,
#if defined(PICO_RP2040) && PICO_RP2040
    /* Leave room for scanvideo's six heap-allocated line buffers. */
    CAL_SAMPLES_PER_LINE = 1,
#else
    CAL_SAMPLES_PER_LINE = 3,
#endif
};

typedef struct {
    p2000t_calibration_state_t state;
    int original, phase;
    uint32_t next_sequence;
    unsigned baseline, baseline_edges, scores[CAL_PHASE_COUNT];
    unsigned forced, completed, verified_score;
    unsigned frames, edges, islands, changes;
    uint32_t previous[CAL_LINES * CAL_SAMPLES_PER_LINE];
} p2000t_calibration_t;

void p2000t_calibration_start(p2000t_calibration_t *cal, int phase,
                              uint32_t sequence);
/* Feed complete packed RGBS frames. The caller adopts cal->phase between
   frames. Only CAL_DONE authorizes a change to the live configuration. */
void p2000t_calibration_frame(p2000t_calibration_t *cal, const uint32_t *frame,
                              uint32_t sequence);

#endif
