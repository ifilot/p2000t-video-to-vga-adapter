/* SPDX-License-Identifier: GPL-3.0-or-later */
/* Apply ICER at the synchronization point. Each test checks the final
   write to ISER directly, including zero for an already-disabled worker. */
#define __dsb() (TEST_ENABLE &= ~TEST_DISABLE)
#define __isb() ((void)0)
#define __dmb() ((void)0)
