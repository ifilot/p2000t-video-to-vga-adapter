/* SPDX-License-Identifier: GPL-3.0-or-later */
#include "p2000t_calibration.h"

enum {
    FRAMES = 4,
    MIN_EDGES = 120,
    /* Scores are expressed per thousand horizontal transitions. */
    MIN_GAIN = 10,
    NEAR_BEST = 6,
    SAMPLE_STRIDE = CAL_WORDS_PER_LINE / CAL_SAMPLES_PER_LINE,
};

/* Map each nonzero four-bit difference to one bit, then sum eight nibbles.
   This runs on core 0 outside the DMA and VGA interrupts. */
static inline uint32_t differences(uint32_t value) {
    value |= value >> 2;
    return (value | (value >> 1)) & 0x11111111u;
}

static inline unsigned count(uint32_t bits) {
    return (((bits + (bits >> 4)) & 0x0f0f0f0fu) * 0x01010101u) >> 24;
}

static void measure(p2000t_calibration_t *cal, const uint32_t *frame) {
    for (unsigned y = 0; y < CAL_LINES; ++y) {
        const uint32_t *line = frame + y * CAL_WORDS_PER_LINE;
        /* Stagger the sampled words so repeated character columns don't
           always fall between probes. Keep at most 1/20 of a frame. */
        for (unsigned i = 0; i < CAL_SAMPLES_PER_LINE; ++i) {
            unsigned x = i * SAMPLE_STRIDE + (7 * y) % SAMPLE_STRIDE;
            uint32_t *previous = &cal->previous[y * CAL_SAMPLES_PER_LINE + i];
            if (cal->frames)
                cal->changes += count(differences(line[x] ^ *previous));
            *previous = line[x];
        }

        /* Two successive transitions indicate a single half-dot island
           or a transient third colour. Carry across words, never rows. */
        uint32_t last = line[0] >> 28;
        uint32_t edge = 0;
        for (unsigned x = 0; x < CAL_WORDS_PER_LINE; ++x) {
            uint32_t word = line[x];
            uint32_t transitions =
                differences(word ^ ((word >> 4) | (last << 28)));
            cal->edges += count(transitions);
            cal->islands +=
                count(transitions & ((transitions >> 4) | (edge << 28)));
            last = word;
            edge = transitions;
        }
    }
    ++cal->frames;
}

static void reset_measurement(p2000t_calibration_t *cal, uint32_t next) {
    cal->next_sequence = next;
    cal->frames = cal->edges = cal->islands = cal->changes = 0;
}

void p2000t_calibration_start(p2000t_calibration_t *cal, int phase,
                              uint32_t sequence) {
    cal->forced = cal->completed = cal->verified_score = 0;
    cal->baseline = cal->baseline_edges = 0;
    cal->state = CAL_WAITING;
    cal->original = cal->phase = phase;
    reset_measurement(cal, sequence + 12);
}

static unsigned score(const p2000t_calibration_t *cal) {
    /* Weight one changed sample half as much as a spatial artefact,
       correcting for the sparse sample and the initial reference frame. */
    unsigned noise = cal->islands +
                     cal->changes * SAMPLE_STRIDE * FRAMES / (2 * (FRAMES - 1));
    return noise * 1000u / cal->edges;
}

static int choose_phase(const p2000t_calibration_t *cal) {
    unsigned best = cal->baseline;
    for (unsigned i = 0; i < CAL_PHASE_COUNT; ++i)
        if (cal->scores[i] < best)
            best = cal->scores[i];

    /* Prefer a phase with a tick of margin on both sides. Among equally
       clean candidates prefer the smaller change to horizontal alignment. */
    int result = cal->original;
    unsigned distance = CAL_PHASE_COUNT;
    for (int i = 1; i < CAL_PHASE_COUNT - 1; ++i) {
        int phase = P2000T_CONTROL_MIN_PHASE + i;
        unsigned delta = phase < cal->original ? cal->original - phase
                                               : phase - cal->original;
        if (cal->scores[i - 1] <= best + NEAR_BEST &&
            cal->scores[i] <= best + NEAR_BEST &&
            cal->scores[i + 1] <= best + NEAR_BEST && delta < distance) {
            result = phase;
            distance = delta;
        }
    }
    return result;
}

void p2000t_calibration_frame(p2000t_calibration_t *cal, const uint32_t *frame,
                              uint32_t sequence) {
    if (cal->state < CAL_WAITING || cal->state > CAL_VERIFYING ||
        (int32_t)(sequence - cal->next_sequence) < 0)
        return;

    measure(cal, frame);
    cal->next_sequence = sequence + 1;
    if (cal->frames < FRAMES)
        return;

    if (cal->edges < MIN_EDGES * FRAMES ||
        cal->changes >
            CAL_LINES * CAL_SAMPLES_PER_LINE * 8 * (FRAMES - 1) / 20) {
        /* No useful pattern or too much movement. Wait for a steadier page
           before starting. Never loop through a sweep on moving video. */
        cal->phase = cal->original;
        if (cal->state == CAL_WAITING)
            reset_measurement(cal, sequence + 25);
        else
            cal->state = CAL_INTERRUPTED;
        return;
    }

    unsigned value = score(cal);
    if (cal->state == CAL_WAITING) {
        cal->baseline = value;
        cal->baseline_edges = cal->edges;
        if (!cal->forced && value <= MIN_GAIN) {
            cal->state = CAL_UNCHANGED;
            return;
        }
        cal->state = CAL_SCANNING;
        cal->phase = P2000T_CONTROL_MIN_PHASE;
    } else if (cal->edges * 2 < cal->baseline_edges ||
               cal->edges > cal->baseline_edges * 2) {
        cal->state = CAL_INTERRUPTED;
        cal->phase = cal->original;
        return;
    } else if (cal->state == CAL_SCANNING) {
        cal->scores[cal->completed++] = value;
        if (cal->phase < P2000T_CONTROL_MAX_PHASE) {
            ++cal->phase;
        } else {
            cal->phase = choose_phase(cal);
            cal->state =
                cal->phase == cal->original ? CAL_UNCHANGED : CAL_VERIFYING;
        }
    } else {
        if (value + MIN_GAIN < cal->baseline &&
            value * 4 <= cal->baseline * 3) {
            cal->verified_score = value;
            cal->state = CAL_DONE;
        } else {
            cal->state = CAL_UNCHANGED;
            cal->phase = cal->original;
        }
        return;
    }
    /* The next DMA frame is already in flight at the old phase. */
    reset_measurement(cal, sequence + 3);
}
