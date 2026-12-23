# SAA5050 screen-test cartridges

## Edge flicker test

Load **`edgetest.bin`** as a 16 KiB P2000T SLOT1 image. It boots directly
to page 1. Use the number row or keypad to select a page. All three are
static, with no cursor, clock, flashing characters or automatic page changes.

| Key | Page | What to watch |
|---|---|---|
| 1 | Letter edges | Compare white on blue (A, C) with blue on white (B, D). D1 and D2 repeat the two teletext lines from the original capture. |
| 2 | Color edges | Each pair has fine stripes above wide stripes. A–C isolate red, green and blue against black. E and F reverse blue and white. G–I switch all three channels. |
| 3 | Alignment | Compare the same strokes at the left, center and right. Check for broken vertical ticks, crawling edges or speckles inside the solid bands. |

Let the page settle after each switch. Report the page, row or band, and
location, for example “1, D1, right side of WERELD” or “2, E, fine bars
only”. Compare the same page at each adapter setting. The letter labels on
page 2 use K for black, W for white, R/G/B for red/green/blue and C/M/Y for
cyan/magenta/yellow.

## Original engineering page

`screentest.bin` renders the 24-by-40 SAA5050 test page recovered from the `DATA`
statements in the tokenized BASIC cassette
[`SAA5050 Test Page.cas`](https://github.com/p2000t/software/blob/main/cassettes/Grafische%20demo%27s/SAA5050%20Test%20Page.cas).
The control bytes are described in the
[P2000T SAA5050 overview](https://www.retrospace.nl/Philips_P2000T_homecomputer.html).

## Build both cartridges

Run these commands from this directory.

```sh
make
make verify
```

The flashable images are `edgetest.bin` and `screentest.bin`. The build requires `z80asm`
and Python 3. The signer covers the first 8 KiB bank using the count and
16-bit checksum fields in the P2000 cartridge header.
