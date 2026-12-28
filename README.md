# P2000T video-to-VGA adapter

[![Build firmware](https://github.com/ifilot/p2000t-video-to-vga-adapter/actions/workflows/build.yml/badge.svg)](https://github.com/ifilot/p2000t-video-to-vga-adapter/actions/workflows/build.yml)
[![License](https://img.shields.io/badge/license-GPL--3.0--or--later%20%2F%20CERN--OHL--S--2.0-blue.svg)](#license)
[![Latest release](https://img.shields.io/github/v/release/ifilot/p2000t-video-to-vga-adapter?label=version)](https://github.com/ifilot/p2000t-video-to-vga-adapter/releases/latest)

![Two Philips P2000T computers displaying the original RGBS output and converted VGA output](assets/p2000t-video-to-vga-hero.jpg)

Connect a Philips P2000T to a modern VGA monitor. The adapter plugs into the
P2000T's RGB video output and turns it into a sharp, stable 640×480 VGA
picture. It is built around a Raspberry Pi Pico or Pico 2 and is powered from
any 5 V USB supply.

## Features

- **Plug and play:** connect the P2000T, a VGA monitor and USB power, then
  switch on.
- **Crisp, steady picture:** the P2000T screen is captured and shown on the
  monitor at 640×480, 60 Hz.
- **Board support** includes Pico, Pico W and Pico 2.
- **Friendly "no signal" screen:** when the P2000T is switched off, the monitor
  shows a "no connection" screen instead of going blank.
- **Status light** on Pico and Pico 2 breathes slowly while seeking a signal
  and blinks during capture. The Pico W LED stays off.
- **Automatic adjustment** on firmware v1.1.0 uses the picture from your
  P2000T to choose when to sample each dot. No PC or test cartridge is needed.
- **See the P2000T on your PC:** a Windows viewer shows the P2000T
  screen live over USB and saves screenshots.
- **Open hardware:** PCB design files and a 3D-printable enclosure styled after
  the P2000T are included.

## Hardware

<p align="center">
  <img src="assets/render-exploded.jpg" alt="Exploded view of the adapter with its connections: the DIN-6 socket goes to the P2000T RGB output, the VGA connector to a monitor and the micro-USB port to a 5 V power supply" width="49%">
  <img src="assets/render-pcb.jpg" alt="The populated adapter PCB with a Raspberry Pi Pico 2, the VGA connector and the DIN-6 socket" width="49%">
</p>

The adapter has three connections:

| Connector | Goes to |
| --- | --- |
| DIN-6 socket | RGB video output of the P2000T |
| VGA connector | Your monitor |
| Micro-USB (on the Pico) | A 5 V USB power supply, or a PC for the viewer |

The PCB design files are in [`pcb/`](pcb). For a flush-mounted Pico 2,
the [enclosure](enclosure/README.md) includes a ribbed tray,
recessed M3 × 8 screws, BOOTSEL and reset buttons, and an LED light pipe.
Download the [STLs and print guide](enclosure/README.md#printing) or
the [Prusa XL project](enclosure/enclosure-XL.3mf).
For a flush-mounted Pico W (RP2040), use the [v2w tray and top plate](enclosure/v2w.md).

## Getting started

1. Download the firmware for your board from [Downloads](#downloads).
2. Hold the **BOOTSEL** button on the Pico while plugging it into your PC. It
   appears as a USB drive.
3. Copy the `.uf2` file onto that drive. The Pico restarts with the new
   firmware.
4. Connect the P2000T, the monitor and USB power, and switch the P2000T on.
5. Leave a page with several lines of text still for about four seconds.
   With firmware v1.1.0, the edges may shimmer briefly as the adapter adjusts.

### If letters flicker or have coloured speckles

Leave the P2000T showing text and restart the adapter by unplugging and
reconnecting its USB power. The adapter checks the picture once it sees
enough detail. A blank screen or fast animation can delay adjustment.
The [SAA5050 test page](#downloads) also works.

The adapter keeps the result until power is removed. Previously saved settings
take priority and can survive a firmware update. You can still
[run a full check from the viewer](#calibrate-the-picture).

If even the **NO CONNECTION** screen looks poor, check the VGA cable and
the monitor's automatic adjustment. That screen is generated on the adapter
and is independent of P2000T capture timing.

## Downloads

- [Latest Pico firmware](https://github.com/ifilot/p2000t-video-to-vga-adapter/releases/latest/download/p2000t-vid2vga-pico.uf2)
- [Latest Pico W firmware](https://github.com/ifilot/p2000t-video-to-vga-adapter/releases/latest/download/p2000t-vid2vga-pico-w.uf2)
- [Latest Pico 2 firmware](https://github.com/ifilot/p2000t-video-to-vga-adapter/releases/latest/download/p2000t-vid2vga-pico2.uf2)
- [SAA5050 screen-test cartridge](https://github.com/ifilot/p2000t-video-to-vga-adapter/releases/latest/download/p2000t-screentest.bin)
- [Latest Windows capture viewer installer](https://github.com/ifilot/p2000t-video-to-vga-adapter/releases/latest/download/p2000t-vid2vga-capture-windows-setup.exe)
- [Latest portable Windows capture viewer](https://github.com/ifilot/p2000t-video-to-vga-adapter/releases/latest/download/p2000t-vid2vga-capture-windows.zip)

## Desktop viewer

The Windows viewer, **P2000T VID2VGA Capture**, shows the P2000T screen live
on your PC over USB. The monitor keeps working at the same time.

![P2000T VID2VGA Capture v1.1.0 showing the SAA5050 Engineering Test Page](assets/capture-viewer-v1.1.0.png)

*The v1.1.0 screenshots use a recorded USB session. On your PC, **Pico port**
shows the adapter's COM port in place of **USB replay**.*

### Connecting

1. Install the viewer with the [installer](#downloads), which adds it to the
   Start menu and includes an uninstaller. Or unpack the portable ZIP and run
   `p2000t-vid2vga-capture.exe` from there. The installer is not signed, so
   Windows SmartScreen may ask you to confirm the first time.
2. Plug the Pico's micro-USB port into the PC instead of a USB power supply.
   The PC then powers the adapter.
3. Start the viewer. It connects to the first Pico it finds. If it picks the
   wrong one, click **Disconnect**, choose the port under **Pico port** and
   click **Connect**.

The original Pico and Pico W need firmware v1.0.1 or later for the viewer.
On a Pico W, use the Pico W firmware. Only one program can use the adapter's
USB port at a time, so close any serial terminal first.

### Using the viewer

- The picture is shown at the largest sharp size that fits the window.
  **View > Fit to window** fills the window instead.
- **Save PNG** saves the current screen at its original size, whatever the
  window size.
- When the P2000T is off, the viewer shows the same "no signal" screen as the
  monitor.
- The status bar shows **Live video** while frames arrive. **Viewer FPS** and
  **Frame gap** show how smoothly they come in. Busy screens, such as the test
  pattern above, arrive more slowly than plain text. Hover over the status
  text to see the firmware version.

### Calibrate the picture

With viewer and firmware v1.1.0, you can start a full scan even if the Pico
has already adjusted the picture or you have saved settings.

1. Display the [SAA5050 Engineering Test Page](#downloads) on the P2000T.
   Several lines of stationary text also work.
2. Wait for **Live video**, then choose **Adapter → Calibrate picture**.
3. Click **Start calibration** and keep the picture still for about four
   seconds. A sliders icon and progress bar appear in the right VGA margin.

| Scanning the 21 sampling phases | Checking the result |
| --- | --- |
| [![Scan after 14 phases with the starting score marked by a dashed line](assets/calibration-scan-v1.1.0.png)](assets/calibration-scan-v1.1.0.png) | [![Applied phase −4 with the noise score reduced from 444 to 4](assets/calibration-result-v1.1.0.png)](assets/calibration-result-v1.1.0.png) |

Shorter bars mean less noise. The dashed line marks the starting score.
In this example, **Applied phase −4** means the Pico changed from phase 0
to −4, reducing the score from 444 to 4 per 1,000 edges. The gold bar marks
the selected phase. **Kept phase** means no better phase passed the
stability check, so the Pico kept the original setting.

**Cancel** restores the starting phase during a scan. **Run again** repeats
the measurement.

The result applies immediately to VGA and USB. It lasts until the adapter
loses power. The viewer leaves saved settings alone. The VGA indicator
stays out of USB screenshots.

## More information

The [viewer guide](gui/README.md) covers building the viewer, including an
engineering build with calibration and diagnostic tools for development.
Building the firmware, the USB serial commands and the capture modes are
described in the [technical notes](docs/technical-notes.md).

## License

Firmware and viewer sources are
[GPL-3.0-or-later](LICENSES/GPL-3.0-or-later.txt). Hardware design files are
licensed under CERN-OHL-S-2.0; see [pcb/LICENSE.md](pcb/LICENSE.md).
