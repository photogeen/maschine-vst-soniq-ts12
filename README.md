# soniq-TS12 for Maschine+

A CreativeCave port of [TS Reborn](https://github.com/rommix0/ensoniq-ts-reborn) by Anthony C. Bartman. Run TS-12 OS 3.10 on standalone Maschine+ with emulated 68000, OTTO sound chip and ESP effects. This instrument requires the six original ROM files listed below.

[Install with Chrome](https://photogeen.github.io/creativecave-plugins/installer/?instrument=soniq-TS12) · [Download SD ZIP](https://github.com/photogeen/maschine-vst-soniq-ts12/releases/latest) · [CreativeCave instruments](https://photogeen.github.io/creativecave-plugins/)

![Browser preview](screens/overview.png)

## Playing

![Performance](screens/preview-1.png)

**Version 0.1.4** · Faster CPU and wave ROM access, idle serial channels and silent AUX processing. The decoded wave tables use about 2 MiB of extra RAM per instance. Update PANEL if upgrading from before 0.1.3. New instances start in ECO. Projects saved before 0.1.3 open in Original mode to preserve the sound.

**FX button visible but stuck on SHAPE?** Maschine+ can keep the original two-page mapping inside a saved project. Load soniq-TS12 from the instrument list in a separate empty Sound slot. Open PANEL → FX and turn encoder 1 to choose ECO or Original. Match the old bank, preset and settings before moving any patterns. Keep the original project until you have checked the new sound.

Select **Instrument → VST3 → CreativeCave → soniq-TS12** in the first Sound slot. Allow a few seconds for the firmware to boot. Press button 4 for PANEL. Touch BANK or PRESET and turn to browse the original display names. R2, R3 and R4 each contain 60 sounds, numbered 00–59. Fresh U0 and U1 duplicate the first two ROM sets, so the browser omits them.

![Bank selector](screens/bank-list.png)
![Program selector](screens/preset-list.png)

* **PLAY** offers bank, preset, level, random selection, pitch bend, modulation, pressure and damper. Toggle Random back to Off before rolling again.
* **SHAPE** offers transpose, velocity scaling, both TS patch select switches, low cut, high cut, pan and stereo width. Switch behavior depends on the selected sound. Filters, pan and width are host-side processing.

* **FX** lets you select ECO or Original with encoder 1. ECO routes the dry OTTO signals straight to the output, bypassing the ESP effects program. Original runs the TS-12 effects. Switch between notes because changing modes clears the effect tail. Save the project to keep your choice.

This preview focuses on playing factory sounds. It saves the selection and panel parameters. The workstation sequencer, disk loading, user banks and full sound editor are outside this version. Let the firmware finish loading the new effect after a program change. The plugin briefly queues incoming notes during that transition.

**CPU use** · In standalone engine tests on Maschine+ at 48 kHz with 128 samples per block, ECO used 16–18% of one core for one note and 20–28% for eight notes. Version 0.1.3 used 26–28% and 32–41% in the same tests. These ranges cover the first program in each ROM bank. The Maschine project meter also reflects other tracks and effects. Original mode still uses considerably more CPU.

## Installation

For Maschine+ on NativeOS 2.4 and Maschine 3.7.3. Save your project and back up the card. Export **Settings → System → Advanced → Custom Resources → EXPORT** once for graphical controls. In the Chrome installer choose the card’s **Native Instruments** folder, select soniq-TS12 and PANEL, then add your own TS-12 firmware and wave dumps individually or as ZIPs. The browser checks the files locally. Keep any generated ZIP private.

For manual setup, merge the release ZIP’s Native Instruments folder onto the card and use its Setup.html for PANEL. Put your own files under `Native Instruments/VST/soniq-TS12.vst3/Contents/Resources/roms/` as follows.

| Relative path | Bytes | CRC32 |
|---|---:|---|
| os/ts12_310h.bin | 262144 | 99823433 |
| os/ts12_310l.bin | 524288 | 7e64a659 |
| waves/901401_u41.bin | 2097152 | f98f2085 |
| waves/901301_u43.bin | 1048576 | ce864565 |
| waves/901402_u45.bin | 2097152 | 9dfc4dda |
| waves/901302_u46.bin | 1048576 | ba5a9a95 |

Restart Maschine+, enable **Custom VSTs → RESCAN**, then **Custom Resources → RELOAD**. If the instrument stays silent and BANK shows “Add”, check the indicated file. See the [installation guide](https://github.com/photogeen/creativecave-plugins#installation).

## Building and credits

Use Rust with the x86_64-unknown-linux-gnu target, Python 3, Bash and Zig 0.14.1. Run `./build.sh` for the Atom E3940 Linux build. With Apple Clang run `./build.sh mac --silent` for the no-ROM test, or provide target/mac/Resources/roms locally and run `./build.sh mac --all --labels`. Rebuild graphics with Pillow, ImageMagick and `python3 graphics.py`. The [shared PANEL scripts](https://github.com/photogeen/creativecave-plugins/tree/main/panel) handle Maschine+ navigation.

Thank you to Anthony C. Bartman (@rommix0) and TS Reborn contributors for the emulator. Upstream core copyright © 2026 Anthony C. Bartman. The core in upstream/src is based on the [recorded revision](upstream/REVISION) with changes to the ESP and board routing for ECO mode, plus optimizations in the CPU, memory, OTTO, DUART and resampler. CreativeCave added the VST3 host, performance controls, ROM checks, display-name mapping and Maschine+ artwork and integration. Distributed under [AGPL-3.0-or-later](LICENSE), without warranty. Third-party components retain their licences. The product preview uses AI-generated artwork. ROMs and samples are excluded. This independent project is unaffiliated with Ensoniq or Native Instruments.
