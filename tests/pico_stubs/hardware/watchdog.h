/* SPDX-License-Identifier: GPL-3.0-or-later */
#define WATCHDOG_REASON_TIMER_BITS 1u
static struct {
    uint32_t reason, scratch[8];
} fake_watchdog;
#define watchdog_hw (&fake_watchdog)
static unsigned timeout_ms, feeds;
static bool sdk_marker;
static bool watchdog_enable_caused_reboot(void) {
    return sdk_marker;
}
static void watchdog_enable(unsigned delay, bool pause) {
    (void)pause;
    timeout_ms = delay;
}
static void watchdog_update(void) {
    ++feeds;
}
