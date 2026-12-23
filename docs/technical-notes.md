# Technical notes

Background information for developers and for fine-tuning the capture. For
an overview of the adapter and how to use it, see the [README](../README.md).

## Capture pipeline

- 480×240 RGBs capture using PIO and DMA
- Triple-buffered, frame-boundary VGA updates
- Horizontally qualified CSYNC capture
- 640×480 at 60 Hz RGB444 VGA output
- USB serial controls and capture statistics
- Pico 2 USB screen streaming at a target 25 FPS with a Qt 6 viewer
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

For Pico 2, use a separate build directory:

```sh
cmake -S . -B cmake-build-pico2 -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DPICO_BOARD=pico2
cmake --build cmake-build-pico2 --parallel
```

## USB controls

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

Pico 2 firmware v1.0.0 defaults to `raw` with phase, odd-line correction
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

For a measured source period near 20092 us, start with rate trim `+2`. The
left-edge compensation allows the existing sample phase to remain unchanged;
compare both edges and also try `+1` because one divider step is necessarily
coarser than the calculated ideal correction.

On Pico 2, `c` starts the recommended continuous PackBits screen stream and
`r` starts an uncompressed stream. Press `q` or Escape to stop binary mode and
return to the console. The alignment and artwork commands remain available
silently while a binary stream is active, allowing the desktop viewer to
configure the adapter without interrupting capture. Stream protocol v4 adds a
64-bit Pico monotonic capture-completion timestamp to every record. The
viewer also accepts legacy v3 records. Factory reset restores and immediately
persists the known-good tuple, palette, and artwork in one USB operation.

> [!NOTE]
> Screen streaming is intentionally excluded from the Pico/RP2040 build
> for now so its limited SRAM and established VGA timing remain unchanged.

## Advanced viewer tools

Use **Adapter > Configure Pico 2** to adjust alignment, the independent
odd-line phase correction, and the horizontal sampling-rate trim; choose the
two-tap or 126 MHz window reconstruction; choose the no-connection artwork;
and tune all eight colors.

For capture-quality investigation, **Adapter > Record high-resolution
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
