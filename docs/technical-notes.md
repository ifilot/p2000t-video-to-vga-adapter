# Technical notes

Background information for developers and for fine-tuning the capture. For
an overview of the adapter and how to use it, see the [README](../README.md).

## Capture pipeline

- 480×240 RGBs capture using PIO and DMA
- Triple-buffered, frame-boundary VGA updates
- Horizontally qualified CSYNC capture
- 640×480 at 60 Hz RGB444 VGA output
- USB serial controls and capture statistics
- USB screen streaming on Pico, Pico W and Pico 2 with a Qt 6 viewer
- Selectable raw, legacy guarded, sharp guarded, and Pico 2 three-sample
  126 MHz window reconstruction modes for studying transition instability
- CRC-protected persistence for every Pico 2 reconstruction mode

## Building

Install the Arm GNU toolchain, CMake, and Ninja. On Ubuntu or Debian, install
the required build packages with:

```sh
sudo apt update
sudo apt install cmake ninja-build gcc-arm-none-eabi \
  libnewlib-arm-none-eabi libstdc++-arm-none-eabi-newlib git python3
```

Configure and build the Pico firmware:

```sh
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DPICO_BOARD=pico
cmake --build build --parallel
```

For the original Pico W (RP2040), use its own board profile. GP25 selects
the wireless chip. This build leaves the wireless chip and its LED unused.
In `raw` mode it uses the same sync-aligned two-tap capture and scanline
edge correction as Pico 2. It skips groups of four settled dots when no
background transition needs alignment. The serial status should report
`sync=WAIT edge_repair=on`. The six-sample window modes remain Pico 2 only.
The Pico W defaults to phase +1 (about 7.94 ns later), odd-line correction
0 and rate trim 0. This kept page 1 crisp and cleared the remaining glitches
on page 2 row H on the mirrored DIN prototype. The serial `p` command
restores the board's default phase. Saved settings still take precedence
at startup.

```sh
cmake -S . -B cmake-build-pico-w -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DPICO_BOARD=pico_w
cmake --build cmake-build-pico-w --parallel
```

For Pico 2, use a separate build directory:

```sh
cmake -S . -B cmake-build-pico2 -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DPICO_BOARD=pico2
cmake --build cmake-build-pico2 --parallel
```

### Pico 2 startup and runtime recovery

The Pico 2 build gives each SDK software spin lock a four-byte slot. In
the failing v1.1.0 test build, the video free-list lock (3) and timer
lock (10) occupied the same aligned 16-byte region. Two non-maskable
timer samples caught core 0 retrying the exclusive access in
`sleep_until` with interrupts masked. USB, DMA and VGA interrupts were
pending. Only the first eight scanlines had been queued, before the
first input frame or calibration measurement. The wider spacing keeps
these accesses apart regardless of where the linker places the array.

The Pico 2 startup watchdog checks that the main loop observes 300 VGA
frames within eight seconds. A startup timeout enters BOOTSEL. If the
**RP2350** drive appears unexpectedly, copy a known working Pico 2 UF2 to it.

After 300 frames, all three boards use an eight-second runtime watchdog.
Only the foreground loop can refresh it, and only after the VGA frame
counter advances. The no-signal artwork counts, so the adapter can work
without a computer or video input. A runtime timeout restarts the firmware
from flash. Saved settings survive. The viewer may need to reconnect.
The USB banner and `s` report the previous timeout stage for the current
boot. This identifies the last foreground activity, which can include time
spent servicing interrupts.

The VGA interrupts have priority over capture DMA, which has priority over
the background TinyUSB worker. A direct CDC write, flush or FIFO reset on
core 0 temporarily masks only that worker. The firmware preserves pending
USB work and restores the previous interrupt enable state. This prevents
an incoming command from waiting on an endpoint lock held by the writer it
interrupted. The hardware USB interrupt stays enabled during the guard.

## Automatic phase adjustment

Firmware v1.1.0 checks the image after signal lock on all three boards.
Leave several lines of text visible for about four seconds. The check runs
on the adapter even when it is powered by a USB charger. Saved configurations
take priority at boot. An update can leave those settings in flash.

To repeat the check, close the viewer, open the Pico USB serial port (115200,
DTR enabled) and press `a` in raw mode. Press `s` to read `Calibration state`.
During `scanning` and `verifying`, `phase` is the trial value and `live_phase`
is the last accepted setting. `waiting` means the adapter is looking for a
usable picture. `adjusted` means it applied a better phase. `unchanged` means
the starting picture was already clean or no reliable improvement was found.
Manual timing edits cancel the check. A single out-of-range frame period
is excluded from scoring. The adapter keeps signal lock for 100 ms from
the last credible interval. Sustained loss restores the accepted phase.
Unattended checks restart on reacquisition. A guided scan keeps its request
ID, interrupted state and scores until another run or settings change.

The check only changes fine phase in RAM. It leaves odd-line correction,
rate trim, geometry, palette and saved settings alone. The firmware counts
adjacent colour transitions and compares a staggered sample of each frame
with its predecessor (1/60 on Pico and Pico W, 1/20 on Pico 2). It waits on
blank or rapidly changing screens. If the starting score warrants a sweep,
it tries all 21 phases, skipping two frames
after each change and measuring four. Both neighbours of a candidate must
also score near the minimum. A final four-frame check must improve the
starting score by at least 25% and more than 10 points per thousand edges.
A changing scene can invalidate the sweep. Retry with a steady page.

### Guided calibration over USB

In raw two-tap mode, **Adapter → Calibrate picture** forces the full sweep
even on a clean page. It uses the same conservative acceptance criteria as
the startup check. The icon in the VGA margin is generated during scanout.
The stream flag `P2000T_STREAM_FLAG_CALIBRATING` lets the viewer display the same
icon without adding pixels to saved PNGs.

Configuration flag bit 3 advertises support independent of the version banner.
Control opcodes 17, 18 and 19 start, poll and cancel a check. Use the same
nonzero 32-bit request ID in the value field. Only a matching ID can cancel
a running scan. The viewer polls every 100 ms. The firmware abandons a
pending GUI scan if streaming ends or polling stops for three seconds.

The reply uses a CRC-protected 64-byte configuration record with magic
`P2CA`. [The shared header](../src/p2000t_control_protocol.h) defines byte
offsets. Scores and counts are little-endian. Every reply includes all
completed scores in phase order so the graph tolerates a missed update.
The firmware queues settings and calibration snapshots separately. When
both are pending, they take turns at record boundaries. The artwork field
of a calibration reply is reserved and set to zero.
The score counts isolated half-dots and half the estimated number of changed
samples per 1,000 horizontal edges. The score is an index and may exceed 1,000.

## USB controls

Compare successive `s` reports when diagnosing a freeze. `loops` counts
foreground iterations, `dma_arms` counts capture starts, and `last_dma_us`
records the last capture completion interrupt in microseconds since boot.
`rx_stall_frames` counts frames in which the PIO stalled while attempting
to push a sample into its full receive FIFO. The hardware flag is sticky,
so several stalls in a single frame count once. For compatibility this
value also occupies the existing `line_deadline_misses` field. The stream
sets the corresponding deadline flag on each affected frame. These counters
cannot detect every possible source of bad timing.

On RP2040, press `s` twice several seconds apart and compare
`sync_stall_intervals`. It counts polling intervals in which the VGA
timing FIFO stalled. A rising count can explain monitor blackouts even
when the input stays locked and `lost` and `id_gaps` stay constant.
The VGA timing interrupt has priority over the capture DMA interrupt
so it can refill the FIFO while capture prepares the next frame.

Connect to the Pico USB serial port and press `h` for help. Useful commands are
`s` for status, `[`/`]` for vertical position, `,`/`.` for sample phase, and
`;`/`'` for the odd-line phase correction. Use `{`/`}` to make the complete
captured line narrower or wider and `w` to reset that rate trim. `<`/`>` moves
the horizontal start, `d` toggles raw/guarded-second-tap reconstruction,
while `1`, `2`, or `3` selects the no-connection artwork.
Each phase tick is nominally 7.94 ns. Each rate step changes the PIO divider by
1/256 and moves the right edge by approximately 0.94 captured pixel while
leaving the sync-anchored left edge in place. Positive odd-line phase samples
odd physical source lines later. Positive rate trim widens every line.

With the adapter powered over USB, turn off the P2000T to see the no-connection
screen on VGA. The artwork choices are Green phosphor (`1`), Synthwave (`2`)
and Beacon (`3`, the default in v1.0.0). Beacon replaces Amber circuit in
slot 3. Turn the P2000T back on to resume live video.

Pico 2 firmware v1.0.1 defaults to `raw` with phase, odd-line correction
and rate trim all at zero. This uses the [EDGE6 capture path](edge-flicker-audit.md)
with sync-aligned two-tap sampling and edge correction on the VGA and USB
outputs. The original Pico retains its raw phase-zero defaults.

Guarded-second-tap reconstruction uses the later sample
for both corresponding VGA pixels unless it matches neither the first tap nor
the following dot's first tap; that isolated intermediate color is replaced
by the current dot's first tap. Pico 2 window reconstruction captures a complete
high-resolution frame and decodes one source line per main-loop service slice;
this retained physical VGA output during live USB validation. Both window capture and
EDGE6 correction are enabled by default on Pico 2. To omit both, use
`-DP2000T_WINDOW_CAPTURE_ENABLED=OFF`. Existing explicitly saved settings remain
authoritative until the user invokes factory reset. Existing v0.3.x records are
migrated when next saved.

Leave rate trim at zero while checking phase. Frame duration alone is
a [poor guide to the horizontal sampling rate](edge-flicker-audit.md).
Compare the left and right edges before changing trim manually.

On all three boards, `c` starts the recommended continuous PackBits screen stream and
`r` starts an uncompressed stream. Press `q` or Escape to stop binary mode and
return to the console. The alignment and artwork commands remain available
silently while a binary stream is active, allowing the desktop viewer to
configure the adapter without interrupting capture. Stream protocol v4 adds a
64-bit Pico monotonic capture-completion timestamp to every record. The
viewer also accepts legacy v3 records. Factory reset restores and immediately
persists the known-good tuple, palette, and artwork in one USB operation.

On RP2040 the USB task holds a completed capture buffer only while packing
its three 14,400-byte bitplanes. It releases the buffer before compression,
checksum calculation or transmission. The six scanvideo buffers, 1 KiB CDC
transmit FIFO and 256-byte PackBits staging area leave room for that snapshot.
Pico 2 uses its larger scratch area to release the capture buffer sooner.
The viewer rate depends on screen content, encoding and USB throughput.
The VGA output still runs at 60 Hz.

## Advanced viewer tools

These tools are only in the engineering build of the viewer, configured with
`-DP2000T_ENGINEERING_TOOLS=ON`. See the [viewer guide](../gui/README.md#engineering-build).

Use **Adapter > Configure Pico** to adjust alignment, the independent
odd-line phase correction, and the horizontal sampling-rate trim; choose the
two-tap or 126 MHz window reconstruction; choose the no-connection artwork;
and tune all eight colors.

On Pico 2, **Adapter > Record high-resolution
diagnostics** saves a full-frame 63 MHz CSYNC trace and repeated, sync-triggered
126 MHz raw RGBS bursts without reconstruction or palette conversion. See the
[diagnostic recording and analysis guide](diagnostics.md).

For intermittent edge artifacts, **Adapter > Capture calibration sweep**
automatically tests an inclusive sample-phase x horizontal-rate range against
a static source screen. It waits a configurable number of frames after every
acknowledged change, saves multiple consecutive PNGs per setting, and records
the setting and source-frame sequence in a CSV manifest inside a timestamped
analysis directory. The odd-line correction remains fixed at its current
value, and the original live settings are restored after completion or
cancellation.

For unattended optimization, display the supplied SAA5050 screen-test
cartridge and choose **Adapter > Run engineering-screen autotune**. The viewer
forces sharp raw reconstruction, evaluates every phase/rate-trim pair, then
tunes the physical odd lines independently and validates the winner over a
longer run. It applies the result live without writing flash. Every retained
frame, modal candidate image, odd/even instability measurement, one-dot color
transient count, and selection decision is written to a timestamped analysis
directory. See the [engineering autotune guide](engineering-autotune.md).

For AI-directed investigation, the invisible **Codex lab agent** owns the
Windows Pico connection without opening the viewer. Codex can query live state,
apply non-persistent sampling settings, explicitly persist a chosen tuple,
request settled multi-frame captures, receive modal/instability
metrics, inspect the PNGs, and adapt the next experiment without a person
operating a GUI. The Windows agent and WSL client exchange
atomic JSON files through `D:\tmp\p2000t-codex-lab`; see the
[Codex lab guide](codex-lab.md).
The [windowed reconstruction design](windowed-reconstruction.md) explains
the six-tap PIO path and its per-frame evidence counters.
