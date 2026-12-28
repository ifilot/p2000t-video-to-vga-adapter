/* SPDX-License-Identifier: GPL-3.0-or-later */
static unsigned guarded_calls;
static void check_guard(void) {
    assert(TEST_DISABLE == TEST_MASK);
    assert(!(TEST_ENABLE & TEST_MASK));
    ++guarded_calls;
    TEST_DISABLE = 0;
}
static uint32_t tud_cdc_write(const void *src, uint32_t count) {
    (void)src;
    check_guard();
    return count;
}
static void tud_cdc_write_flush(void) {
    check_guard();
}
static void tud_cdc_write_clear(void) {
    check_guard();
}
