/* SPDX-License-Identifier: GPL-3.0-or-later */
#if PICO_RP2040
#define FIRST_USER_IRQ 26
#define NUM_IRQS 32
#define PICO_STDIO_USB_LOW_PRIORITY_IRQ 31
static struct {
    uint32_t iser, icer;
} fake_nvic;
#define TEST_ENABLE fake_nvic.iser
#define TEST_DISABLE fake_nvic.icer
#define TEST_MASK (1u << 31)
#else
#define FIRST_USER_IRQ 46
#define NUM_IRQS 52
#define PICO_STDIO_USB_LOW_PRIORITY_IRQ 51
static struct {
    uint32_t iser[2], icer[2];
} fake_nvic;
#define TEST_ENABLE fake_nvic.iser[1]
#define TEST_DISABLE fake_nvic.icer[1]
#define TEST_MASK (1u << 19)
#endif
#define nvic_hw (&fake_nvic)
