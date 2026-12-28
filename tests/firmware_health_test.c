/* SPDX-License-Identifier: GPL-3.0-or-later */
#undef NDEBUG
#include <assert.h>

#include "p2000t_capture_timing.h"
#include "p2000t_replies.h"
#include "p2000t_usb_tx.h"
#include "p2000t_watchdog.h"

static void test_guard(void) {
    uint8_t bytes[64] = {0};
    TEST_ENABLE = TEST_MASK;
    assert(p2000t_usb_write(bytes, sizeof(bytes)) == sizeof(bytes));
    assert(TEST_ENABLE == TEST_MASK);
    p2000t_usb_flush();
    assert(TEST_ENABLE == TEST_MASK);
    p2000t_usb_clear();
    assert(TEST_ENABLE == TEST_MASK);
    TEST_ENABLE = 0;
    p2000t_usb_flush();
    assert(TEST_ENABLE == 0 && guarded_calls == 4);
}

static void test_timing(void) {
    p2000t_capture_timing_t t = {0};
    p2000t_record_dma(&t, 1000000, false, false);
    assert(!p2000t_signal_recent(t.last_dma_us, t.last_valid_us));
    p2000t_record_dma(&t, 1020092, false, false);
    assert(p2000t_signal_recent(1020091, t.last_valid_us));
    p2000t_record_dma(&t, 1060276, false, true);
    assert(t.last_dma_us != t.last_valid_us && t.stalled_frames == 1);
    assert(p2000t_signal_recent(t.last_dma_us, t.last_valid_us));
    p2000t_record_dma(&t, 1080368, false, false);
    assert(t.last_dma_us == t.last_valid_us && t.stalled_frames == 1);
    p2000t_record_dma(&t, 1120552, false, false);
    p2000t_record_dma(&t, 1160736, false, false);
    assert(p2000t_signal_recent(1180368, t.last_valid_us));
    assert(!p2000t_signal_recent(1180369, t.last_valid_us));
    p2000t_record_dma(&t, 1200920, true, true);
    assert(t.last_valid_us == 1200920 && t.stalled_frames == 2);
    p2000t_record_dma(&t, t.last_dma_us + (1ull << 32) + 20092, false, false);
    assert(t.period_us == UINT32_MAX && t.last_valid_us == 1200920);
}

static void test_replies(void) {
    p2000t_replies_t q = {0};
    uint8_t settings[P2000T_CONFIGURATION_STATE_SIZE] =
        P2000T_CONFIGURATION_STATE_MAGIC;
    uint8_t report[P2000T_CONFIGURATION_STATE_SIZE] = P2000T_CALIBRATION_MAGIC;
    uint8_t dest[P2000T_CONFIGURATION_STATE_SIZE];
    p2000t_queue_reply(&q, settings);
    p2000t_queue_reply(&q, report);
    assert(p2000t_take_reply(&q, dest) &&
           !memcmp(dest, settings, sizeof(dest)));
    report[CAL_REPORT_COMPLETED] = 9;
    p2000t_queue_reply(&q, report);
    p2000t_queue_reply(&q, settings);
    assert(p2000t_take_reply(&q, dest) && !memcmp(dest, report, sizeof(dest)));
    assert(p2000t_take_reply(&q, dest) &&
           !memcmp(dest, settings, sizeof(dest)));
    assert(!p2000t_take_reply(&q, dest));
}

static void test_recovery(void) {
    p2000t_watchdog_t w = {0};
    assert(p2000t_watchdog_start(&w));
    p2000t_watchdog_service(&w, 299);
    assert(!w.runtime && !feeds);
    p2000t_watchdog_service(&w, 300);
    assert(w.runtime && timeout_ms == 8000 && feeds == 1);
    for (unsigned i = 0; i < 1000; ++i)
        p2000t_watchdog_service(&w, 300);
    assert(feeds == 1);
    p2000t_watchdog_service(&w, 301);
    assert(feeds == 2);
    p2000t_stage(STAGE_STREAM);
    sdk_marker = true;
    watchdog_hw->reason = WATCHDOG_REASON_TIMER_BITS;
    p2000t_watchdog_t reboot = {0};
    assert(p2000t_watchdog_start(&reboot));
    assert(reboot.previous_stage == STAGE_STREAM && !reboot.runtime);
#if PICO_RP2350
    assert(!p2000t_watchdog_start(&reboot));
#endif
    sdk_marker = false;
    assert(p2000t_watchdog_start(&reboot));
}

int main(void) {
    test_guard();
    test_timing();
    test_replies();
    test_recovery();
}
