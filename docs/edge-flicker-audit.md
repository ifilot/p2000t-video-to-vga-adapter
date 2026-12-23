# P2000T letter and color-edge flicker

Reviewed v0.4.1 at `afc04ff`, the [schematic](../pcb/p2000t-video-to-vga-adapter.pdf),
the [PCB nets](../pcb/p2000t-video-to-vga-adapter.kicad_pcb) and archived Pico 2
captures from August 28–29, 2026. The initial review used archived data.
The December follow-up used a live board and USB capture, without a scope.

**The strongest lead is sampling time relative to RGB transitions.** The USB
frames already contain the flicker. In two default-setting runs every change
outside the animated prompt touched a horizontal color boundary on an odd
physical source line. A VGA cable, resistor DAC or monitor alone cannot cause
that pattern in the USB data. The recordings cannot separate the P2000T
output, DIN cable, input conditioning and Pico sampling clock.

## Live follow-up on December 23, 2026

**Page 1 of [edgetest.bin](../screentest/README.md) looked steady on VGA
with window-early, phase 0, odd correction 0 and trim 0.** The Pico 2 ran
v0.4.1 with the mirrored DIN profile, first line 57 and horizontal start 48.
The host applied the settings temporarily. This trial covers the letter page
on one P2000T, so validate the color and alignment pages before generalizing.

The black-to-white boundary at D1–D5 alternated between columns 10 and 11.
With the factory settings, frame 2 of the 60-frame run alternated across
all 50 source lines. Frame 4 had a straight edge. In 19 of 60 captures
every successive line stepped in or out, and in 14 the edge was straight.
Only physical **even** lines changed at this white border. The B/D lettering
changed on physical **odd** lines. The different behavior of the two regions
explains why optimizing only the letter strokes can miss the border problem.

| Policy | Phase | Odd | Frames | Frames with a jagged edge¹ | Text changes per pair² |
|---|---:|---:|---:|---:|---:|
| Late | 0 | +1 | 60 | 60 | 25.08 |
| Early | −1 | +1 | 40 | 0 | 58.03 |
| Early | 0 | 0 | 25 | 0 | 0 |
| Late | 0 | 0 | 25 | 25 | 0 |
| Early | −2 | +2 | 25 | 0 | 199.21 |
| Early | 0 | 0 | 150 | 3 | 0 |

¹ A frame counts once if the first nonblack column varies within any one
of A, B, C or D. Each band is 50 source rows starting at y=19, 69, 119 or 169.
² Count RGB changes from x=36 onward in those bands between adjacent saved
images. All runs used trim 0. Local run suffixes in table order under
`build-lab-20261223/runs/experiment-20261223-` are `073838-03a06f11`,
`073913-69e298aa`, `074016-9e414ce1`, `074020-1a017a60`, `074024-960531ee`
and `074032-40a21b77`.

The user confirmed a straight border with residual text shimmer at early −1
and a steady border and text at early 0 with odd correction 0. Over 19.17 s
the latter produced 147 identical frames. Each of the remaining three
differed by a single source pixel at x=10 (viewer y=378, 194 and 138).
The modal image differed from the baseline at 75 border positions and ten
previously flickering text positions. All ten now matched the corresponding
strokes in the repeated B block. The experiment measures USB samples and
cannot rule out changes between captures.

### Page 2 on the same board

The user saw teeth on H (green to magenta) and J (red to green). In the
120-frame baseline `074215-2f121221`, x=106 changed 1,481 times on H, 1,173
times on J and four times on I. Black appeared between two nonblack colors.
Another 231 changes at x=82 in F were at the start of the white background.
All runs below used the same window-early 0/0 timing unless stated otherwise.

To check stripe geometry, discard the duplicated viewer rows. Use x=106–477
inclusive and 20 source rows per band starting at y=19 for A. Each band
begins with its foreground and alternates every six samples in the top ten
rows and every twelve in the bottom ten. Compare each frame to this pattern
from [the cartridge generator](../screentest/edgepages.py). Check x=82
separately. A modal image alone misses occasional changes.

* **EDGE1 failed on VGA.** It replaced an isolated black first half-dot
  between two stable colors with the following color when they shared
  no lit channels. This removed 1,860 black seam pixels from the modal
  image, but four of 150 captures in `075034-6d159a2d` had widespread
  errors. The monitor flashed orange. Sequence timing sometimes rose
  from 60.28 to 80.37 ms. Switching to window-late bypassed the repair
  and restored regular timing in `075128-d13371a0` and `075158-bbac2e3e`.
* **EDGE2 still flashed.** Reducing the pause between lines from 100 to
  60 µs restored normal capture cadence. All 390 images in
  `075252-3667e69c` and `075346-8cd7ea9f` matched the expected H and J
  stripes. All remaining changes were at x=82, mostly on F. The monitor
  still flashed occasionally and the adapter reported two USB no-signal
  records. The experiment PNGs do not include those messages.
* **EDGE3** records frame timing at window DMA completion, before the
  line-by-line decode. Previously the VGA core could still be checking
  the preceding frame's timestamp while a new frame was being decoded.
  The 85 ms period and 100 ms age limits are unchanged. The trial yields
  50 µs between lines and also services pending work with an idle USB
  console. At an even black-to-color transition with at least ten black
  and sixteen solid color samples it uses the later edge. This matches
  the steady background edge on page 1. In replay it changed just three
  samples at x=10 in the 150 saved page 1 frames.

**EDGE3 passed the live flicker check on this adapter.** The user saw a
steady picture without orange flashes or teeth. In `075708-a14ddae3`,
frames 1–287 were identical page 2 images over 35.70 seconds. Frames
288–300 showed page 1 and all matched the earlier page 1 modal image
pixel for pixel. The next run `075813-18bd8973` was tagged for page 1
but the machine was back on page 2. All 120 frames matched the first 287.
Ignore the whole-run mismatch scores across page changes.

The VGA lost-frame count stayed at its initial 2 and scanline ID gaps
stayed at 1 between VGA frames 286 and 6,699. The USB stream reported
789 frames and zero no-signal records. The VGA counter only counts lost
frames without a new buffer. Neither counter detects every possible fault.
The F stripes remain **steady but uneven**. The first white sample after
blue stays blue, yielding widths of 7/5 and 13/11 instead of 6/6 and
12/12. This is the same 460-sample geometry error as in the baseline.

### Fraxxon and full-rate capture

The user reported jerky movement on EDGE3. Capture timestamps advanced by
60.28 ms per sequence in the game sections of `080004-e5968985` and
`080028-25d7fe59`. At 16.59 captures/s the 60 Hz VGA output repeats a
source image for three or four refreshes. The USB viewer sampled 8.30
frames/s. Switching EDGE3 to two-tap raw at phase −1 and odd 0 restored
49.77 captures/s. The user confirmed smoother steering and firing. USB
received 24.89 frames/s during gameplay in `080129-90729300` and
`080152-ea408732`. The cost was visible on returning to page 2, with
2,291 pixel changes across 29 comparisons in `080239-093f507a`.

Use the sequence difference divided by elapsed Pico capture time for the
input rate. For gameplay only, use frames 103–180, 1–68, 359–500 and
1–298 respectively in those four game runs. Exclude loading and menus.
Check the console's VGA swaps and stale buffers independently. Comparing
successive moving frames against a modal image misclassifies game motion
as flicker. The tests do not measure keypress-to-display latency.

* **EDGE4** kept the one-clock CSYNC wait and the middle sample of each
  triplet. It captured at full rate. During the streaming trial, VGA
  adopted 6,230 of 8,290 new captures between counter reads. USB held
  a capture buffer while packing, sometimes for more than two source
  periods. The stale count rose by 2,061. On page 1 all 3,460 changes
  in 100 frames were at x=10 (`080845-6393f695`). On page 2 all 4,975
  changes in 180 frames were at x=82 or 106 (`080650-11f87dcf`).
* **EDGE5** tried allocating a fourth 57,600-byte frame permanently.
  The Pico did not return over USB and required a manual BOOTSEL reset.
  The cause of the startup failure is unconfirmed. Do not deploy EDGE5.
* **EDGE6** uses the original three capture buffers. In stable two-tap
  mode USB copies a snapshot into the idle window scratch area, releases
  the capture buffer, then packs the snapshot. The VGA and USB paths
  repair separate scanline copies. The repair accepts partial channel
  turn-on at a transition, such as a red sample between green and magenta.
  A solid bar returning to black within four character cells is protected
  to avoid shortening the moving ship. Replaying all 440 saved fast-mode
  game frames through the C correction left every pixel unchanged.

**EDGE6 passed the live motion and edge check.** The user reported clean
edges and smooth motion on VGA. The board stayed at 252 MHz. During the
first counter interval the capture count rose from 246 to 8,866 and the
VGA swap count rose from 246 to 8,866. No completed frames were overwritten
and the scanline gap count stayed at 1. The input disappeared twice around
changes of program, with two USB no-signal records and the VGA loss count
rising from 2 to 646. This was not an uninterrupted signal test.

* In `081431-5573ddab`, the first 243 images cover 10.03 seconds of
  Fraxxon at 49.77 captures/s and 24.14 saved USB images/s. The ship
  appeared at 51 horizontal positions. After horizontal alignment, its
  red silhouette matched the most common shape in 242 images. Some
  scoreboard strokes briefly changed from red to white on both fast
  and slow builds. Their origin remains open. The recording ended in
  a source timeout after the game returned to the menu.
* In `081220-ae3c49ea`, `081255-8485cebe`, `081343-e8bccb09` and
  `081541-3bcab4b8`, 819 page 1 images and 65 page 2 images matched the
  earlier steady references exactly. The 12 page 3 images were mutually
  identical. Exclude 13 blank startup images and two page transitions.
  The second run timed out after 271 images during a USB stall. Judge
  motion on the monitor, since USB can miss several source frames.
  The fixed F stripe-width discrepancy remains.

The trial at `d0d54f2` used `-DPICO_BOARD=pico2 -DP2000T_EDGE_TEST=ON`.
Starting with v1.0.0, build with `-DPICO_BOARD=pico2` and the correct DIN
profile. The standard build includes EDGE6 when window capture is enabled.
It defaults to **raw, phase 0, odd 0, trim 0** without stored settings.
In this build the raw control selects the fast, corrected two-tap path.
Window-early retains the slower vote before repair. The diagnostic counters
exclude the scanline repairs. The new rules can still remove a deliberate
half-dot or shorten a long solid area by one sample. They assume the tested
dot alignment and need validation on other material and horizontal settings.

## Earlier recommendation from the August archive

In **Adapter → Configure Pico 2**, record the live settings. Compare the
factory `window-late` at phase 0 with **126 MHz windows, atomic early endpoint**
(`window-early`) at phase **−1**. Keep odd correction **+1**, rate trim **0**,
first line **57** and horizontal start **48** for the recorded comparison.
Changes apply live. Leave **Save to Pico** and **Factory reset** alone during
the test. Restore the original values afterwards.

Run the same static page in A–B–A order. Check blue text on white, reverse
text, the mosaic, the left border and moving content on VGA. Compare at least
100 settled captures per pass. The early setting is a candidate for text,
with some extra shimmer elsewhere. It is the **−1** trial, distinct from the
[rejected −2 trial](capture-optimization-log.md#2026-08-29--v041-whole-screen-default).
The original Pico only has the two-tap path.

## What the saved images show

The three region columns count changes across all adjacent pairs of **saved**
images. The last column gives the average per pair. USB skips captures, so
these counts describe what reached the viewer.

| Page and setting | Saved images | Left edge x=10 | Blue text panel¹ | Other | Total per pair |
|---|---:|---:|---:|---:|---:|
| Teletext, raw −1 | 100 | 5,443 | 8,500 | 0 | 140.8 |
| Teletext, late 0 | 100 | 4,921 | 2,244 | 0 | 72.4 |
| Teletext, early −1 | 50 | 416 | 0 | 311 | 14.8 |
| Source menu, late 0 | 50 | 842 | — | 1,277 | 43.2 |

¹ Viewer rows 340–377, excluding x=10. All four runs used odd +1 and trim 0.
The early trial moved 222 changes into the mosaic band, 11 into the title,
32 into the reverse caption and 46 into the footer. Its most frequent color
per pixel differed from late 0 at 118 static positions. Of these, 115 were
at x=10. The other three, (369,352), (343,364) and (357,372), changed from
white to blue. A steady pixel can still be the wrong color.

* **Teletext, late 0** had 7,165 changes at 186 positions. At viewer
  (309,352) the color changed in 89 of 99 comparisons. This is physical
  line 233 under the firmware's numbering. A shorter repeat with identical
  settings averaged 39.0 changes per pair, so the exact improvement needs
  replication.
* **Source menu, late 0** had 2,119 changes at 131 positions, all blue ↔ white
  or blue ↔ black. Its stored reference was the other page. Ignore the
  cross-page mismatch score and use the menu's own frames.
* Both late runs had zero changes on physical even lines. This is specific
  to these pages and settings. The raw comparison changed on both parities.
  At x=10, blue ↔ black involves only one channel. Inter-channel skew alone
  cannot explain all of the flicker.

### Reproducing the image counts

Use the local lab archive under `runs/experiment-20260829-` with suffixes
`065911-18ee1746`, `071058-e1868a06`, `070533-23215d57` and
`073009-62b5f25e` in table order. The short repeat was `070436-00fcffb0`.
The original recordings live outside this repository.

Read PNGs in `frames.csv` order, check each doubled row pair is identical,
and keep the first row of each pair. With zero-based 480×240 coordinates,
physical line = 57 + y. Exclude only the teletext prompt at y=220–226
(viewer rows 440–453). Count any RGB difference once per pixel per image
pair. For the edge check, compare each changed position in that run's
`modal.png` with its immediate left and right neighbors. At least one neighbor
must differ. Divide the total by the number of saved images minus one.

## Signal path and timing

**The mirrored DIN matters when probing.** [Issue 1](https://github.com/ifilot/p2000t-video-to-vga-adapter/issues/1)
records reversed contacts 1/5 and 2/4. [CMake](../CMakeLists.txt#L52)
defaults to the [mirrored mapping](../src/p2000t_capture.h#L76). The archived
raw headers agree, with sync bit 1 and channel map `0xb1`. Verify with the
sync waveform before trusting the silkscreen. J2 is raw, J3 is inverted and
pin 5 is ground on both.

| J2 / J3 pin | Path | GPIO | Signal on mirrored v1 | Signal by schematic label |
|---|---|---|---|---|
| 1 | R1, D1, U3 | GP16 | Red | Sync |
| 2 | R2, D1, U1 | GP17 | Sync | Red |
| 3 | R3, D2, U4 | GP18 | Blue | Green |
| 4 | R4, D2, U2 | GP19 | Green | Blue |

The [renderer](../src/p2000t_video_renderer.c#L220) and
[USB packer](../src/p2000t_usb_stream.c#L180) both decode active-low RGB.
GP0–11 and GP12/13 agree with the VGA DAC and H/V nets. With ideal 3.3 V
outputs and a 75 Ω load the four resistors in parallel give about 0.686 V
at full scale. Wrong DIN selection would generally break lock or channel
order consistently.

**Input timing merits measurement.** The schematic specifies
[74LVC1G14GV,125](https://www.lcsc.com/product-detail/C131093.html) and
[BAT54A,215](https://www.lcsc.com/product-detail/C130910.html) via its LCSC
fields. Each 1 kΩ resistor drives a clamp and a Schmitt inverter.
Nexperia specifies [5 pF typical input
capacitance](https://assets.nexperia.com/documents/data-sheet/74LVC1G14.pdf)
and [up to 10 pF per BAT54A diode at 1 V reverse bias](https://assets.nexperia.com/documents/data-sheet/BAT54A.pdf).
An illustrative 10–15 pF load gives an RC time constant of 10–15 ns. That
is comparable with the 7.94 ns capture tick. Actual delay and channel skew
require measurement. Equal delay on all paths largely cancels against
sync. Differences in edge direction, threshold, source drive and capacitance
matter. Check for component substitutions on the assembled board.

**The digital evidence shows separate channel transitions.** I rechecked
the [R2](capture-optimization-log.md) 15-block set covering lines 57–296.
In the August 28 diagnostic archive these are the 16-line sessions at
`215945`, `222207`, `222240` through `222333`, `223416` and `223427`.
All 132 raw bursts passed the repository's [record checks](../tools/analyze_diagnostics.py)
without overrun or RX-stall flags. Across 1,980 rising-edge intervals, CSYNC
stayed within 16,124–16,126 samples at 252 MHz, averaging 16,125.17.
The 15 full timing traces also showed five broad sync pulses per vertical
group, with ordinary horizontal pulses of 288–289 ticks at 63 MHz.

On that earlier test page, 18,898 white-to-black edges showed green changing
first and red following one or two diagnostic samples later (about 4–8 ns
between sampled transitions). To reproduce, use the measured rising edges
with room for a full visible line, inspect offsets 4,300–14,399 and select
raw `0x0` followed by `0xd` with at least ten stable samples on each side and
at most two intervening samples. Compare the first changes of bits 3 and 0.
These are conditioned GPIO observations on a different page. They do not
locate the delay in a specific component.

**The firmware samples close enough to an edge to change its decision.**
The [window PIO](../src/p2000t_window_capture.pio#L97) takes three samples
per half-dot. [Atomic voting](../src/p2000t_reconstruction.h#L59) picks
the repeated color. A small timing shift from A,A,B to A,B,B flips the
result even when the ambiguity counter stays zero. Early versus late alone
only changes all-distinct triplets. The trial also moved the entire window.

* The [start delay](../src/p2000t_capture.c#L324) adds four ticks for window
  capture. The raw sample offsets are 6 and 16, while window centers are 1
  and 11. Relative to the same detected edge at zero trim, the centers
  therefore land **one tick earlier** than the comments claim. The raw PIO
  also [polls every two ticks](../src/p2000t_capture.pio#L93) while window
  mode uses a one-tick WAIT. Preserve the calibrated timing until an A/B
  comparison verifies any change to the constant.
* Keep trim at 0. The [README's +2 suggestion](../README.md#L90) conflicts
  with [R3 and C13](capture-optimization-log.md). One step changes the
  divider by about 1,953 ppm versus about 175 ppm measured line-rate error.
  Near the right edge, +2 moves the sampling point by nearly two output
  pixels. Frame duration alone is a poor calibration input.

### Bench checks before changing components

1. On the teletext page trigger on conditioned CSYNC at J3-2 for mirrored v1.
   Compare red and green at J2-1/4 and J3-1/4 on the same blue/white edge.
   Use matched low-capacitance probes with short ground returns. Compare
   both polarities and neighboring line parities. Check blue at pin 3 for
   the left border. Avoid loading the high-impedance nodes after R1–R4.
2. Measure edge spread relative to CSYNC as well as red-to-green skew.
   If the spread exists at J2, repeat with a short known-good cable. If it
   grows between J2 and J3, investigate the input network and local 3.3 V
   rail before revising parts. If J3 is stable, concentrate on sample phase.
3. Keep the same source, cable and page when comparing firmware. Sweep
   odd correction 0, +1, +2 at fixed phase and policy, then vary phase alone.
   Check for displaced strokes as well as fewer changes. Avoid a global
   temporal filter based on one page.

## Separate firmware findings

* **USB console can force a false no-signal screen.** With CDC open and
  streaming off, the [main loop](../src/firmware.c#L1297) sleeps 5 ms after
  each [one-line decode](../src/p2000t_capture.c#L762). The 239 intervening
  waits alone cost 1,195 ms against an [85 ms period limit and 100 ms age
  limit](../src/p2000t_capture.c#L73). Use the pending-work delay in the
  idle console path too and replace the blocking 100 ms connection delay.
  Test disconnected, console idle, streaming, and after stopping a stream.
  This predicts loss of the source image, separate from letter flicker.
* **Zero deadline misses provide no assurance in this build.** The
  [counter](../src/p2000t_capture.c#L162) and per-frame field have no
  increment path. Record production RX stalls, DMA-to-publication delay,
  frame age and VGA scanline ID gaps independently. The default recordings
  show 60.28 ms per captured sequence and typically 120.55 ms per USB image
  because the [stream skips every other capture](../src/p2000t_usb_stream.c#L31).
* **Diagnostics reject the factory mode.** The [recorder](../src/p2000t_diagnostics.c#L454)
  shares scratch space with window capture. The [command handler](../src/firmware.c#L1096)
  stops streaming and ignores a failed start. Select raw live and wait for
  a completed switch before recording, then restore the prior mode. The
  viewer should handle this transition or report the rejection. Also guard
  load and factory reset during diagnostics since both can re-enable windows.
* Both builds [request 252 MHz at 1.30 V](../src/firmware.c#L1218), above the
  [specified Pico and Pico 2 clock rates](https://www.raspberrypi.com/documentation/microcontrollers/pico-series.html).
  Check unit and temperature sensitivity separately. The observed spatial
  pattern gives little reason to attribute it to general CPU instability.

Release ELF builds for Pico and Pico 2 linked successfully with the local SDK
and pico-extras. All six host tests passed. These checks do not exercise live
PIO timing, VGA scanout or analog signal integrity.
