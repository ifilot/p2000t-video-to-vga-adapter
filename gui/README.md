# P2000T VID2VGA Capture

This deliberately small Qt 6 application discovers Raspberry Pi Pico USB CDC
ports, starts the binary RGB111 screen stream, verifies every frame with
CRC-32, and displays every 480×240 capture scanline twice as a square-pixel
480×480 image. It supports lossless PackBits or raw records and can save the
current frame as a PNG. When the P2000T signal is absent, the viewer reports
which of the three embedded no-connection screens the VGA output is showing
and reproduces that complete 640×480 screen from the same RGB444 artwork,
bitmap font, and overlay coordinates used by the firmware.

The viewer uses the largest whole-number zoom that fits the window in
physical display pixels. This keeps fine text and stripes even at fractional
Windows display scaling. **View > Fit to window** fills the available space
at any zoom. An image larger than the available space also scales to fit.
**Save PNG** writes the original displayed frame at its native dimensions,
independent of window zoom.

With Pico 2 firmware v1.0.1, artwork slot 3 displays Beacon and the factory
capture mode is Raw two taps with phase, odd-line correction, and rate trim
all set to zero. The standard firmware build applies EDGE6 correction to
that mode on both VGA and USB. Settings already saved to the adapter take
precedence over the factory defaults.

The application carries its retro-computing icon in the Qt resources and as a
multi-resolution Windows executable icon; no separate image files are needed
beside the packaged executable. Its menu actions use a matching late-1990s
Linux desktop-inspired icon set embedded in the same resource bundle.

When launched, the viewer attempts to connect to the first detected Pico USB
CDC port and start the selected stream encoding. Manual port refresh and
connect/disconnect controls remain available. File > Exit and
Help > About provide the standard application menu entries.

USB stream protocol v4 carries a 64-bit Pico monotonic capture-completion
timestamp. The viewer accepts both v4/72-byte and legacy v3/64-byte headers
and shows the timestamp in the status tooltip. It reads the Pico firmware
version from the USB startup banner and uses it to reproduce the VGA version
label and select Amber circuit or Beacon for artwork slot 3. If the banner
is missing, it uses the viewer version for the label and assumes Amber
circuit for v3 streams and Beacon for v4 streams.

The status bar shows whether the viewer is receiving live video. **Viewer
FPS** counts valid frames received over the last second. **Frame gap**
shows the longest wait between incoming frames in each quarter-second,
which makes brief pauses visible even when the frame rate stays near 25.
Both charts keep approximately 15 seconds of history. A USB error count
appears when the viewer rejects any records.

Hover over the connection status to see the firmware version, Pico frame
sequence, payload size, average USB data rate, and the Pico timestamp in
microseconds since Pico startup. The USB stream normally sends every other
capture, so the frame sequence can skip numbers.

The firmware command `c` starts the recommended PackBits stream, `r` starts a
raw stream, and `q` returns it to the normal USB console. Use a streaming-enabled firmware build for Pico, Pico W or Pico 2.
On Pico W the default phase is +1. The viewer can use either stream encoding
on all three boards. PackBits generally gives a higher frame rate on text.

## Engineering build

The public viewer includes **Adapter → Calibrate picture**. Follow the
[guided procedure](../README.md#calibrate-the-picture) to force a full check
of all 21 phases. Firmware v1.1.0 also handles
[automatic phase adjustment](../docs/technical-notes.md#automatic-phase-adjustment)
independently. For development,
configure with `-DP2000T_ENGINEERING_TOOLS=ON`: the Adapter menu then gains
the tools below, the Codex lab bridge starts, and the headless lab agent is
built as well.

```sh
cmake -S gui -B build-gui-engineering -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DP2000T_ENGINEERING_TOOLS=ON
cmake --build build-gui-engineering --parallel
```

**Adapter > Configure Pico** opens
a modal with exact spin boxes for capture alignment, an artwork selector, an
independent odd-line sampling-phase correction, and a whole-line sampling-rate
trim, raw/guarded/sharp reconstruction and Pico 2 126 MHz window policies,
plus eight RGB444 color rows with channel spinners and color pickers.
Every edit is sent to the Pico
immediately for live debugging. Reload from Pico retrieves the saved flash
copy, Factory reset restores the known-good firmware defaults and immediately
persists them, and Save to Pico writes the current values as a CRC-protected
persistent copy. These controls require
firmware containing the matching structured control protocol.

**Adapter > Capture calibration sweep** automates repeatable alignment tests
against a static P2000T screen. Choose inclusive ranges for fine sample phase
and horizontal rate trim, the number of streamed frames to discard after each
change, and the number of consecutive PNGs to retain. The odd-line phase and
source-dot reconstruction mode stay at their current values. After choosing a
parent directory, the viewer creates a
timestamped `p2000t-analysis-*` directory containing lossless 480x480 PNGs,
`manifest.csv` with the requested settings, actual source-frame sequence, Pico
capture-completion timestamp, and host UTC receipt time, and `session.txt` with
the sweep and original settings. Progress can be
cancelled at any time; completed and cancelled sweeps restore the original
phase, odd-line phase, and rate trim. Partial images and the manifest are kept
when a sweep is cancelled or a write fails. The viewer remembers the last
selected parent directory. Setting acknowledgements are retried and time out
with the requested and last-reported values instead of leaving a sweep waiting
indefinitely.

**Adapter > Run engineering-screen autotune** is the unattended path for the
supplied SAA5050 test cartridge. It exhaustively scores all 357 phase/rate
combinations using the firmware's raw two-tap mode, selects the base timing from
physical even lines, then tests all 21 odd-line corrections against physical
odd lines and validates the combined winner. The original live settings are
restored on cancellation or error. A successful winner remains active for
inspection but is deliberately not saved to flash. The output directory
contains every labeled retained frame, one modal PNG per candidate,
`frames.csv`, `candidates.csv`, `session.json`, and `result.json`. See
[the engineering autotune guide](../docs/engineering-autotune.md) for the
scoring definition and log schema.

The engineering build also produces the separate, headless
`p2000t-vid2vga-lab-agent.exe`, which public Windows packages never include.
The agent and the engineering viewer both support the same shared-directory **Codex lab bridge**. On a Windows
development machine its default root is
`D:\tmp\p2000t-codex-lab`. The repository client
`tools/p2000t_lab.py` can query status, shut down the agent, or submit one
acknowledged experiment at
a time, including optional phase, rate, odd-line phase, reconstruction,
reference-modal, settling-frame, and capture-frame controls. Successful
experiments leave their live setting active so Codex can adapt from it;
cancellation and errors restore
the pre-experiment timing. Only the separate, explicit `save` command writes
the current live tuple to Pico flash and waits for a matching stored-state
acknowledgement. Each run saves the request, exact frames and sequences, modal
image, spatial/temporal metrics, firmware correction counters, and result JSON. See
[the Codex lab guide](../docs/codex-lab.md).

### High-resolution diagnostics (Pico 2 only)

**Adapter > Record high-resolution diagnostics** records a lossless CSYNC
timing trace followed by repeated 252 MHz raw RGBS bursts covering up to sixteen
contiguous physical source lines. The viewer validates each CRC-protected record
before appending it to `capture.p2td` and writes a CSV byte index alongside it.
The adapter needs to be in a two-tap mode because window capture shares the
diagnostic sampling buffer.
See [the diagnostic format and analysis guide](../docs/diagnostics.md).

## Windows build with MSYS2

Open an **MSYS2 UCRT64** shell and install the compiler, CMake, Ninja, and Qt 6:

```sh
pacman -S --needed mingw-w64-ucrt-x86_64-toolchain \
  mingw-w64-ucrt-x86_64-cmake mingw-w64-ucrt-x86_64-ninja \
  mingw-w64-ucrt-x86_64-qt6-base
```

Configure and compile from the repository root:

```sh
cmake -S gui -B build-gui -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build-gui --parallel
```

The executable is `build-gui/p2000t-vid2vga-capture.exe`. To prepare a
self-contained viewer package with the required Qt DLLs:

```sh
cmake --install build-gui --prefix build-gui/package
windeployqt6 --release --no-translations \
  --exclude-plugins qpdf,qsvg,qsvgicon \
  build-gui/package/p2000t-vid2vga-capture.exe
```

MSYS2 runtime DLLs reported by `ldd` may also need to be copied into the
package when it will run outside an MSYS2 UCRT64 environment. Redistributed Qt
DLLs must be accompanied by their corresponding terms from
`/ucrt64/share/licenses/qt6-base`. The SVG and PDF plugins are excluded because
the viewer does not use them. GitHub Actions performs both steps for the
release ZIP.

## Windows graphical installer

The preferred package is an NSIS 3 offline installer inspired by the P2000M
viewer. It installs the complete deployed application under Program Files,
creates desktop and Start-menu shortcuts, upgrades an existing installation
in place, and registers a conventional Windows uninstaller. Install NSIS 3
and make `makensis.exe` available on `PATH`, then run from PowerShell after
preparing a self-contained deployment directory:

```powershell
gui/packaging/create_windows_installer.ps1 `
  -Stage dist/viewer -Version 1.1.0 `
  -Output dist/p2000t-vid2vga-capture-windows-setup.exe `
  -WorkDirectory installer-work
```

The stage must contain `p2000t-vid2vga-capture.exe`, all runtime DLLs, and
`licenses/GPL-3.0-or-later.txt`. GitHub Actions constructs that tree, compiles
both the installer and portable ZIP on every push and pull request, checks the
installer archive with 7-Zip, and performs fresh-install, in-place-upgrade,
and uninstall smoke tests. Tagged releases publish only after this job passes.

The installer is currently unsigned because no Authenticode certificate is
configured. Windows SmartScreen may therefore request confirmation on first
launch.
