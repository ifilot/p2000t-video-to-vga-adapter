/* SPDX-License-Identifier: GPL-3.0-or-later */
#ifndef P2000T_USB_TX_H
#define P2000T_USB_TX_H

#include "hardware/structs/nvic.h"
#include "hardware/sync.h"
#include "tusb.h"

/* pico_stdio_usb runs tud_task in a software IRQ on core 0. Direct CDC
   calls bypass its stdio mutex. A receive completion must never preempt a
   writer holding TinyUSB's device mutex, even when write implicitly flushes.
   Keep USBCTRL, DMA and scanvideo available. Only core 0 uses this guard. */
_Static_assert(PICO_STDIO_USB_LOW_PRIORITY_IRQ >= FIRST_USER_IRQ &&
                   PICO_STDIO_USB_LOW_PRIORITY_IRQ < NUM_IRQS,
               "Reserve a user IRQ for the stdio USB worker");
#define USB_WORKER_MASK (1u << (PICO_STDIO_USB_LOW_PRIORITY_IRQ % 32u))
#if PICO_RP2040
#define USB_WORKER_REG(reg) (nvic_hw->reg)
#else
#define USB_WORKER_REG(reg)                                                    \
    (nvic_hw->reg[PICO_STDIO_USB_LOW_PRIORITY_IRQ / 32u])
#endif

static inline uint32_t defer_usb_worker(void) {
    const uint32_t enabled = USB_WORKER_REG(iser) & USB_WORKER_MASK;
    USB_WORKER_REG(icer) = USB_WORKER_MASK;
    __dsb();
    __isb();
    return enabled;
}

static inline void restore_usb_worker(uint32_t enabled) {
    /* NVIC ISER is write-one-to-set. SDK irq_set_enabled(true) would
       discard a completion that became pending during the write. */
    __dmb();
    USB_WORKER_REG(iser) = enabled;
}

static inline uint32_t p2000t_usb_write(const void *source, uint32_t count) {
    const uint32_t enabled = defer_usb_worker();
    const uint32_t written = tud_cdc_write(source, count);
    restore_usb_worker(enabled);
    return written;
}

static inline void p2000t_usb_flush(void) {
    const uint32_t enabled = defer_usb_worker();
    tud_cdc_write_flush();
    restore_usb_worker(enabled);
}

static inline void p2000t_usb_clear(void) {
    const uint32_t enabled = defer_usb_worker();
    tud_cdc_write_clear();
    restore_usb_worker(enabled);
}

#undef USB_WORKER_MASK
#undef USB_WORKER_REG
#endif
