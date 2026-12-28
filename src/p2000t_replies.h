/* SPDX-License-Identifier: GPL-3.0-or-later */
#ifndef P2000T_REPLIES_H
#define P2000T_REPLIES_H

#include "p2000t_control_protocol.h"
#include <stdbool.h>
#include <stdint.h>
#include <string.h>

/* The main loop owns both slots. Coalesce successive snapshots of the same
   type and alternate when both are pending so polls cannot starve settings. */
typedef struct {
    uint8_t payload[2][P2000T_CONFIGURATION_STATE_SIZE];
    bool pending[2];
    unsigned next;
} p2000t_replies_t;

static inline bool p2000t_is_calibration_report(const uint8_t *payload) {
    return memcmp(payload, P2000T_CALIBRATION_MAGIC, 4) == 0;
}

static inline void p2000t_queue_reply(p2000t_replies_t *queue,
                                      const uint8_t *payload) {
    const unsigned slot = p2000t_is_calibration_report(payload);
    memcpy(queue->payload[slot], payload, sizeof(queue->payload[slot]));
    queue->pending[slot] = true;
}

static inline bool p2000t_take_reply(p2000t_replies_t *queue, uint8_t *dest) {
    unsigned slot = queue->next;
    if (!queue->pending[slot])
        slot ^= 1u;
    if (!queue->pending[slot])
        return false;
    memcpy(dest, queue->payload[slot], sizeof(queue->payload[slot]));
    queue->pending[slot] = false;
    queue->next = slot ^ 1u;
    return true;
}
#endif
