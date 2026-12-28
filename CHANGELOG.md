# Changelog

Notable project changes are recorded here.

## 1.1.0

- **Autocalibration** runs on the Pico, Pico W and Pico 2 after startup
  when no settings are saved. Leave a few lines of text still for about
  four seconds. The adapter checks the sampling phase and verifies any
  improvement before applying it. No PC or test cartridge is required.
- **Adapter → Calibrate picture** in the Windows viewer guides a full
  21-phase check and plots live scores. A sliders icon and progress bar in
  the VGA margin show when calibration is active.
- The USB console accepts `a` to repeat the phase check in raw mode. Use
  `s` to see progress and the accepted phase. Calibration never writes flash.
- Pico 2 now gives VGA timing and scanline interrupts priority over the
  capture DMA interrupt, as the Pico and Pico W already do.
- Fixed a Pico 2 startup freeze by separating the SDK's timer and video
  locks in memory. A startup watchdog returns the board to BOOTSEL if VGA
  fails to produce its first 300 frames within eight seconds.
- Protected USB video and diagnostic writes from concurrent TinyUSB
  processing. Capture can preempt the USB worker on all three boards.
- A runtime watchdog now recovers a stalled main loop or VGA renderer.
  Press `s` over USB to see the last timeout stage and capture health.
- Calibration skips isolated timing errors. A sustained loss restores the
  previous phase and retains the interrupted manual scan's scores. Settings
  and calibration updates now have separate pending replies.
- The capture deadline field now counts frames where a full PIO receive
  FIFO stalled sampling. The USB stream marks the affected frames.
- The six-page Dutch manual shows how to run a guided calibration with
  the SAA5050 engineering test page and interpret the noise graphs.

## 1.0.2

- Fixed USB errors reported right after the viewer connects. Stopping a
  stream left part of a record in the Pico's USB buffer, which reached the
  next connection ahead of the startup banner. The firmware now discards
  it, and the viewer ignores anything before the stream starts, so it also
  reads the firmware version correctly from older firmware.
- Fixed black lines on the Pico 2 "no connection" screen. The artwork is now
  read past the flash cache, so it no longer evicts the control core's code
  and delays VGA scanlines.
- The `s` status command reports VGA sync and scanline stalls on every board.
- Simplified the released viewer: it connects, shows and saves the picture.
  Picture settings, calibration, autotune, diagnostics and the Codex lab
  bridge are now only in an engineering build
  (`-DP2000T_ENGINEERING_TOOLS=ON`).

## 1.0.1

- Added raw and PackBits USB screen capture for Pico and Pico W. The Windows
  viewer queues reads during redraws and identifies the connected board.
- Fixed RP2040 VGA blackouts by giving sync timing priority over capture DMA.
- Added a Pico W firmware target with sync-aligned two-tap capture, optimized
  edge correction and a default sampling phase of +1. The wireless chip and
  its LED stay unused.

## 1.0.0

- Made corrected two-tap capture the Pico 2 factory mode, with phase,
  odd-line correction, and rate trim all set to zero.
- Replaced Amber circuit with Beacon as the default signal-loss artwork.
  The viewer uses the firmware version to select the matching artwork and
  render the version label.
- Fixed viewer handling of legacy v3 video records and 32-byte settings
  records. The viewer also reports when window capture blocks diagnostics.

## 0.4.1

- Replaced the monolithic Pico 2 six-tap decode with bounded one-line service
  slices. Live hardware retained VGA throughout repeated 100-frame USB runs
  with zero capture deadline misses.
- Set the Pico 2 factory tuple to `window-late`, phase 0, physical odd-line
  correction +1, and rate trim 0. Whole-screen validation reduced instability
  in the title, mosaic, blue-on-white text, white-on-blue text, and footer.
- Added a persistent USB factory reset which restores the validated capture
  tuple, palette, and artwork and immediately replaces the flash record.
- Added a 64-bit Pico capture-completion timestamp to USB stream protocol v4.
  The viewer accepts legacy v3 records and records both Pico and host times.
- Pico 1 retains its established raw phase-zero defaults.

## 0.4.0 - 2026-08-29

- Set the validated Pico 2 factory tuple to raw/two-tap reconstruction, phase
  -1, physical odd-line correction +1, and rate trim 0. A 100-frame validation
  retained sharp geometry while reducing robust temporal instability by about
  80% relative to phase 0 on the current test screen.
- Disabled continuous six-tap window reconstruction after hardware validation
  proved that its line-rate SRAM traffic can starve VGA scanout even while USB
  capture remains correct. Experimental saved window selections are migrated
  safely to raw on boot.
- Reject all-black saved palettes and substitute the firmware palette for an
  all-black live palette, preventing valid captured frames from being rendered
  as an undiagnosable black source image.
- Added reference-modal erased/filled/recolored pixel diagnostics and robust
  temporal logging which separates coherent high-change frames from the
  ordinary instability total.
- Raised raw diagnostic sampling from 126 MHz to 252 MHz without changing the
  production capture clock. Diagnostic records now use a guarded ACK/retry
  exchange so a CRC failure can be recovered without losing the requested
  burst, and the viewer preserves rejected records for investigation.
- Added direct diagnostic recording to the Codex lab bridge and an offline
  sampling-aperture analyzer for comparing reconstructed output against a
  captured reference image.

- Added a frame-boundary-switchable Pico 2 capture engine which records two
  three-tick 126 MHz windows per source dot into ping-pong scanline buffers and
  reconstructs the normal 480x240 framebuffer without another full-frame
  allocation. This remains engineering code and is not exposed by the stable
  build until its VGA memory contention is eliminated.
- Added sharp guarded reconstruction plus window-center, per-channel majority,
  atomic-early, atomic-late, and parity-aware confidence policies for measured
  engineering experiments. Stable Pico 2 operation defaults to raw.
- Extended the CRC-protected flash record to persist every reconstruction mode
  while retaining read compatibility with v0.3.x settings records.
- Added exact per-frame reconstruction telemetry to the USB stream and Codex
  lab results, including corrected/ambiguous samples, RGB channel corrections,
  active engine, and scanline-deadline failures.
- Fixed tagged release packaging so the generated SAA5050 cartridge binary is
  downloaded with the firmware/viewer artifacts before publishing a release.
### Added

- Pico 2 continuous USB capture streaming for 480×240 planar RGB111 frames,
  with per-frame CRC-32, raw/PackBits selection, non-blocking TinyUSB
  backpressure, and a target rate of 25 FPS.
- Minimal Qt 6 desktop capture viewer for Windows, Linux, and macOS, including
  native Pico CDC discovery, CRC validation, and lossless PNG screenshots.
- MSYS2/UCRT64 Windows viewer build, test, packaging, and release automation.
- P2000M-inspired NSIS graphical Windows installer with Program Files
  deployment, shortcuts, upgrade-aware identity, and a standard uninstaller.
- Viewer menus for application actions and live Pico 2 capture alignment and
  no-connection artwork configuration.
- Late-1990s Linux desktop-inspired icons for viewer connection,
  configuration, exit, and about actions.
- Interactive Pico 2 configuration dialog with exact capture-alignment
  spinners, artwork selection, and eight RGB444 color editors.
- CRC-protected flash persistence and structured USB request/state packets for
  saving and retrieving the complete adapter configuration.
- Tunable odd-source-line phase correction in 7.94 ns steps, available through
  the USB console, structured control protocol, and Pico 2 configuration UI.
- Tunable whole-line capture-rate correction in 1/256 PIO-divider steps, with
  live console and GUI control plus flash persistence.
- Automated viewer calibration sweeps over sample phase and horizontal rate
  trim, with acknowledged setting changes, configurable settling, repeated
  PNG captures, CSV/session metadata, cancellation, and settings restoration.
- Persisted raw/guarded-second-tap SAA5050 source-dot reconstruction, applied
  frame-atomically to VGA and identically to Pico 2 USB captures, with console
  and GUI controls. The mode was selected from offline temporal analysis of a
  1,250-frame calibration sweep.
- Guarded reconstruction now rejects a second-tap color which matches neither
  its own first tap nor the following dot's first tap, suppressing the
  one-clock RGB transition states measured by high-resolution diagnostics.
- Pico 2 high-resolution diagnostic recording with a full-frame 63 MHz CSYNC
  trace, repeated sync-triggered 126 MHz raw RGBS bursts, capture-duration
  overrun detection, CRC-protected lossless records, viewer session recording,
  and a reproducible analysis utility.
- Unattended engineering-screen autotuning in the viewer. It exhaustively
  searches phase and capture-rate trim, independently tunes physical odd-line
  phase, validates the winner, keeps reconstruction raw to prevent blur from
  gaming the score, and records labeled frames, modal PNGs, per-parity temporal
  and spatial metrics, CSV logs, and a machine-readable JSON recommendation.
- Invisible Windows Codex lab agent, shared bridge support in the viewer, and
  a WSL command-line client.
  Codex can directly query adapter state, apply acknowledged non-persistent
  timing/reconstruction settings, capture and score repeated frames, inspect
  the resulting PNG evidence, adapt subsequent experiments, or cancel and
  restore an experiment, explicitly save a chosen tuple after acknowledgement,
  or shut down the agent through an atomic JSON request/response directory.

### Changed

- Calibration sweeps now request an explicit complete setting state, retry a
  missing acknowledgement with a bounded timeout, report mismatched values,
  and remember the last selected analysis parent directory.
- Capture PIO and DMA are quiesced before a flash settings write, and
  acquisition restarts at a clean frame boundary. This prevents flash-safe
  interrupt pauses from corrupting or stopping capture.
- Capture-buffer ownership now permits a short-lived Pico 2 USB reader without
  exposing a buffer that DMA may overwrite or changing the Pico/RP2040 memory
  footprint.
- The desktop viewer duplicates every source scanline for the correct 480×480
  square-pixel display and PNG geometry.
- USB state records now identify signal loss and the no-connection artwork
  actually displayed by the VGA core without transferring stale pixels.
- The viewer now reproduces the complete selected 640×480 no-connection VGA
  screen from embedded RGB444 artwork and a shared pixel-exact overlay layout.
- A transparent retro-computing application icon based on the real P2000T,
  DIN6, and VGA connector silhouettes is embedded in the Qt application and
  the multi-resolution Windows executable resources.
- Windows CI now validates the installer archive and smoke-tests a fresh
  install, same-directory upgrade, and complete uninstall on every commit.
- The viewer now attempts to connect to the first detected Pico USB port at
  startup, and Pico 2 firmware accepts silent configuration commands without
  interrupting its binary screen stream.
- Source-color lookup tables are triple-buffered and adopted at VGA frame
  boundaries so palette changes cannot split a frame between two palettes.
- Viewer configuration edits are now applied to the connected Pico 2
  immediately; flash persistence remains an explicit action.
- The on-board Pico LED now breathes slowly while seeking a P2000T signal and
  blinks at 0.5-second intervals while valid input is present.
- The first captured line now compensates for its distinct sync-entry path
  without the previous one-PIO-tick phase discrepancy.
- Capture timing commands are rebuilt outside the shared frame-buffer lock so
  the VGA core cannot be held off long enough to emit a missing scanline.

## 0.2.0 - 2026-08-27

### Added

- Green-phosphor, synthwave, and amber-circuit no-connection artwork, selectable
  at runtime with USB commands `1`, `2`, and `3`.
- Automatic CMake downloads for the pinned Pico SDK and pico-extras releases.

### Changed

- No-connection artwork now uses a timing-safe 16-color RGB444 indexed
  pipeline with one SRAM palette lookup per pair of pixels.
- Artwork selection is adopted atomically at VGA frame boundaries to prevent
  tearing.
- Linux build requirements and artwork controls are documented in the README.
- GitHub Actions uses the same self-contained CMake dependency setup as local
  builds.

## 0.1.1 - 2026-08-26

### Added

- P2000M-style signal-loss status screen.
- GitHub Actions builds and downloadable artifacts for Pico and Pico 2.
- Automatic GitHub Releases with stable Pico and Pico 2 UF2 filenames when a
  tag is pushed.
- Pico 2 RP2350 build support using the experimental 252 MHz clock setup.

### Changed

- Board selection is now controlled with `PICO_BOARD` in a separate CMake
  build directory.
- Source-frame and no-signal rendering are isolated in a dedicated,
  SRAM-resident renderer module.
- Firmware functions, parameters, constants, state, and public data structures
  now have Doxygen documentation.
- Frame-buffer sequence comparisons remain correct across 32-bit counter
  rollover.

### Removed

- Unused raw-pixel accessor, frame-byte constant, and lowercase font
  normalization left over from earlier capture experiments.

## 0.1.0 - 2026-08-26

### Added

- 480×240 raw RGBS capture with two samples per 6 MHz source dot.
- 640×480 at 60 Hz RGB444 VGA output with vertical line doubling.
- Triple-buffered full-frame capture and frame-boundary display updates.
- CSYNC holdoff and pulse qualification for improved line stability.
- USB status and timing-adjustment commands.
- P2000T SAA5050 screen-test cartridge.

### Changed

- Sample phase 0 is the default.

### Removed

- Obsolete standalone signal-probe firmware.
