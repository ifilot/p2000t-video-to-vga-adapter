/* SPDX-License-Identifier: GPL-3.0-or-later */
#include "p2000t_calibration.h"

#include <stdio.h>
#include <stdlib.h>

#define CHECK(condition)                                                       \
    do {                                                                       \
        if (!(condition)) {                                                    \
            fprintf(stderr, "line %d: %s\n", __LINE__, #condition);            \
            exit(1);                                                           \
        }                                                                      \
    } while (0)

static uint32_t frame[CAL_LINES * CAL_WORDS_PER_LINE];
static p2000t_calibration_t cal;

static void feed(uint32_t word, uint32_t sequence) {
    for (unsigned i = 0; i < CAL_LINES * CAL_WORDS_PER_LINE; ++i)
        frame[i] = word;
    p2000t_calibration_frame(&cal, frame, sequence);
}

static const uint32_t clean = 0x0000dddd;
static const uint32_t noisy = 0x0001dddd;

static void sweep(int low, int high, int fail_validation) {
    p2000t_calibration_start(&cal, 0, 0);
    for (unsigned seq = 1; seq <= 170; ++seq) {
        int stable = cal.phase >= low && cal.phase <= high;
        if (fail_validation && cal.state == CAL_VERIFYING)
            stable = 0;
        feed(stable ? clean : noisy, seq);
    }
}

int main(void) {
    /* Ignore duplicate and unsettled frames, including sequence wrap. */
    p2000t_calibration_start(&cal, 1, UINT32_MAX - 10);
    feed(noisy, 0);
    CHECK(cal.frames == 0);
    feed(clean, 1);
    feed(noisy, 1);
    CHECK(cal.frames == 1 && cal.islands == 0);
    CHECK(cal.edges == CAL_LINES * (2 * CAL_WORDS_PER_LINE - 1));
    for (unsigned seq = 2; seq <= 4; ++seq)
        feed(clean, seq);
    CHECK(cal.state == CAL_UNCHANGED && cal.phase == 1);

    /* A one-sample glitch straddling a word boundary counts once. */
    p2000t_calibration_start(&cal, 0, 0);
    feed(0x00000001, 12);
    CHECK(cal.islands == CAL_LINES * (CAL_WORDS_PER_LINE - 1));

    p2000t_calibration_start(&cal, 0, 0);
    for (unsigned seq = 12; seq < 80; ++seq)
        feed(0, seq);
    CHECK(cal.state == CAL_WAITING && cal.phase == 0);
    for (unsigned seq = 80; seq < 160; ++seq)
        feed(seq % 2 ? clean : ~clean, seq);
    CHECK(cal.state == CAL_WAITING && cal.phase == 0);

    /* Make only a few edges jump, with no isolated half-dots. */
    p2000t_calibration_start(&cal, 0, 0);
    for (unsigned seq = 1; seq <= 170; ++seq) {
        for (unsigned j = 0; j < CAL_LINES * CAL_WORDS_PER_LINE; ++j)
            frame[j] = clean;
        if ((seq & 1) && (cal.phase < 3 || cal.phase > 5))
            for (unsigned j = 0; j < 72 * CAL_WORDS_PER_LINE; ++j)
                frame[j] = 0x000ddddd;
        p2000t_calibration_frame(&cal, frame, seq);
    }
    CHECK(cal.state == CAL_DONE && cal.phase == 4);

    sweep(-5, -3, 0);
    CHECK(cal.state == CAL_DONE && cal.phase == -4);
    sweep(4, 6, 0);
    CHECK(cal.state == CAL_DONE && cal.phase == 5);
    sweep(4, 4, 0);
    CHECK(cal.state == CAL_UNCHANGED && cal.phase == 0);
    sweep(-5, -3, 1);
    CHECK(cal.state == CAL_UNCHANGED && cal.phase == 0);

    p2000t_calibration_start(&cal, 1, 0);
    for (unsigned seq = 12; seq <= 15; ++seq)
        feed(noisy, seq);
    CHECK(cal.state == CAL_SCANNING);
    for (unsigned seq = 16; seq < 24; ++seq)
        feed(0, seq);
    CHECK(cal.state == CAL_INTERRUPTED && cal.phase == 1);
    /* A user-requested check always measures the entire range, including
       on an already clean picture. Keep the original on a tie. */
    p2000t_calibration_start(&cal, -4, 0);
    cal.forced = 1;
    for (unsigned seq = 1; seq <= 170; ++seq)
        feed(clean, seq);
    CHECK(cal.completed == CAL_PHASE_COUNT && cal.phase == -4);
    CHECK(cal.state == CAL_UNCHANGED);
    p2000t_calibration_start(&cal, -4, 0);
    CHECK(!cal.forced && !cal.completed);
    return 0;
}
