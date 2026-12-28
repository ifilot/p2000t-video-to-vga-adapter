/* SPDX-License-Identifier: GPL-3.0-or-later */
#ifndef P2000T_CALIBRATION_ICON_H
#define P2000T_CALIBRATION_ICON_H
#include <stdint.h>

/* Three slider tracks in a 16 x 16 tile. Nibbles are VGA BGR444. */
static inline uint16_t p2000t_calibration_pixel(unsigned x, unsigned y) {
    if (y < 1 || y > 13 || x >= 16)
        return 0;
    unsigned track = y / 5;
    unsigned knob = track == 0 ? 4 : track == 1 ? 11 : 7;
    unsigned row = y - track * 5;
    if (row >= 1 && row <= 3 && x + 1 >= knob && x <= knob + 1)
        return 0x02bf;
    return row == 2 ? 0x0fd4 : 0;
}
#endif
