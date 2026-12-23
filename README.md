# P2000T video-to-VGA adapter

![Two Philips P2000T computers displaying the original RGBS output and converted VGA output](assets/p2000t-video-to-vga-hero.jpg)

[![Build firmware](https://github.com/ifilot/p2000t-video-to-vga-adapter/actions/workflows/build.yml/badge.svg)](https://github.com/ifilot/p2000t-video-to-vga-adapter/actions/workflows/build.yml)
[![License](https://img.shields.io/badge/license-GPL--3.0--or--later%20%2F%20CERN--OHL--S--2.0-blue.svg)](#license)
[![Latest release](https://img.shields.io/github/v/release/ifilot/p2000t-video-to-vga-adapter?label=version)](https://github.com/ifilot/p2000t-video-to-vga-adapter/releases/latest)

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
  shows one of three designs (Green phosphor, Synthwave or Beacon) instead of
  going blank.
- **Status light** on Pico and Pico 2 breathes slowly while seeking a signal
  and blinks during capture. The Pico W LED stays off.
- **Remembers your settings:** picture position, colours and the chosen
  "no signal" screen are stored on the adapter.
- **See the P2000T on your PC:** a Windows viewer shows the P2000T
  screen live over USB and saves screenshots.
- **Easy fine-tuning:** adjust the picture and colours from the viewer,
  or let it tune itself automatically with the screen-test cartridge.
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

The PCB design files are in [`pcb/`](pcb) and the 3D-printed enclosure is in
[`enclosure/`](enclosure). For a flush-mounted Pico W (RP2040), use the
[v2w tray and top plate](enclosure/v2w.md).

## Getting started

1. Download the firmware for your board from [Downloads](#downloads).
2. Hold the **BOOTSEL** button on the Pico while plugging it into your PC. It
   appears as a USB drive.
3. Copy the `.uf2` file onto that drive. The Pico restarts with the new
   firmware.
4. Connect the P2000T, the monitor and USB power, and switch the P2000T on.

To check or adjust the picture, run the
[SAA5050 screen-test cartridge](#downloads) on the P2000T.

## Downloads

- [Latest Pico firmware](https://github.com/ifilot/p2000t-video-to-vga-adapter/releases/latest/download/p2000t-vid2vga-pico.uf2)
- [Latest Pico W firmware](https://github.com/ifilot/p2000t-video-to-vga-adapter/releases/latest/download/p2000t-vid2vga-pico-w.uf2)
- [Latest Pico 2 firmware](https://github.com/ifilot/p2000t-video-to-vga-adapter/releases/latest/download/p2000t-vid2vga-pico2.uf2)
- [SAA5050 screen-test cartridge](https://github.com/ifilot/p2000t-video-to-vga-adapter/releases/latest/download/p2000t-screentest.bin)
- [Latest Windows capture viewer installer](https://github.com/ifilot/p2000t-video-to-vga-adapter/releases/latest/download/p2000t-vid2vga-capture-windows-setup.exe)
- [Latest portable Windows capture viewer](https://github.com/ifilot/p2000t-video-to-vga-adapter/releases/latest/download/p2000t-vid2vga-capture-windows.zip)

## Desktop viewer

USB streaming on the original Pico and Pico W requires firmware v1.0.1 or later.
Use the Pico W download for its board-specific timing and pin configuration.
Only one program can use the adapter's serial port at a time.

The Windows viewer shows the P2000T screen live over USB and can save snapshots
as PNG files. It connects to the first Pico it finds automatically. When no
P2000T signal is present, it shows the same "no signal" screen as the monitor.

Use **Adapter > Configure Pico** to adjust the picture alignment, sharpness
and colours, and to choose the "no signal" screen. Changes show up straight
away. You can undo them, return to the defaults, or save them to the Pico so
they are used the next time it starts.

Install the viewer with the installer, which adds it to the Start menu and
includes an uninstaller, or unpack the portable ZIP and run it from there.

## More information

Building the firmware, the USB serial commands, the capture modes and the
diagnostic tools are described in the [technical notes](docs/technical-notes.md).

## License

Firmware and viewer sources are
[GPL-3.0-or-later](LICENSES/GPL-3.0-or-later.txt). Hardware design files are
licensed under CERN-OHL-S-2.0; see [pcb/LICENSE.md](pcb/LICENSE.md).
