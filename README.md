<p align="center">
  <img src="assets/repo-logo.svg" alt="linux-arm-emulator logo" width="100%">
</p>

# linux-arm-emulator

> 📊 **Docs & visual dashboard:** [docs/README.md](docs/README.md) — repository dashboard, the 4 launcher modes and the start.sh flow generated from this repository's own files.

"Linux/ARM Emulator" is to build/run .Net Core run-time on virtual Linux/ARM device. It is released as a virtual ARM device to encourage a contribution of the system developers that do not have any real embedded devices. It means that you can easily build .net core source and run an executable ARM binary using this emulator.

This repository holds the launcher script (`start.sh`), prebuilt QEMU `vexpress-a9`
kernels and device trees, the kernel/BusyBox/glibc patches and configs used to build
them, and usage notes. The root filesystem images are **not** in the repository; they
are part of the emulator release (see *Download*).

## Requirements

 * Host OS: Ubuntu 14.04 LTS X64 PC (Required RAM Size: 2GiB+)
 * Target Architecture: ARMV7LE
 * Compatible Target Boards: 
  - Ubuntu/ARM 14.04 based testbeds: Raspberry Pi2 Board, Samsung ARM Chromebook
  - Traditional Linux/ARM based testbeds: Odroid (X)U3 , Z3/TM1
 * Host packages (from `doc/README.txt`): `qemu`, `qemu-*`, `libguestfs-*`;
   `uml-utilities` (`tunctl`) and `ifconfig` for the tap network;
   `qemu-arm-static` and `sudo` for the chroot (developer) mode


## Major Goal

 * To enable Linux/ARM Continuous Integration (CI) based on QEMU/chroot
 * To build & run dotnet core components (e.g, coreclr and corefx) such as sandbox
 * To provide the system developers (that don't have embedded boards) with Virtual ARM Device

## Repository layout

```
start.sh                     interactive launcher (QEMU system mode or chroot)
kernel/                      prebuilt zImage + vexpress-v2p-ca9.dtb for Linux 3.10 and 4.3
                             (start.sh boots kernel43-zImage-vexpress)
patch/patch-kernel/          kernel patches and emul-linux-4.5-defconfig
patch/patch-busybox/         busybox-1.24.1 static config
patch/patch-misc/            glibc cdefs.h backport patch
patch/patch-qemu-board/      Buildroot qemu_arm_vexpress_defconfig + run notes
doc/                         README, CHANGELOG, NETWORK, NFS, SSHFS, USB, HOSTFORWARDING,
                             FILESYSTEM, RESIZE-IMAGE, TODO, CONTACTS
```

`start.sh` expects a `platform/` directory next to it (from the emulator release) with:

 * `rootfs-u1404.ext4` — Ubuntu/ARM 14.04 (hard-float ABI)
 * `rootfs-t30.ext4` — Linux/ARM (soft-float ABI)
 * `binding/` — empty mount point used by the chroot mode

and, for the chroot mode, the host folder `/work/nfs`, which is bind-mounted into the guest.

## Usage

```bash
./start.sh          # show the menu
./start.sh 1        # or pass the menu number directly
```

| Menu | Mode | What it does |
|---|---|---|
| 1 | User | Boot Ubuntu/ARM (`rootfs-u1404.ext4`) in `qemu-system-arm -M vexpress-a9 -smp cores=2 -m 1024` |
| 2 | User | Boot Linux/ARM (`rootfs-t30.ext4`) the same way |
| 3 | Developer | Mount `rootfs-u1404.ext4` on `platform/binding/` and enter it with `chroot` (via `qemu-arm-static` on non-ARM hosts) |
| 4 | Developer | The same for `rootfs-t30.ext4` |
| q | | Exit |

Menus 1 and 2 use a tap network (`-net tap,ifname=tap0`). Create `tap0` first:

```bash
sudo apt-get install uml-utilities
sudo tunctl -u `whoami` -t tap0
sudo ifconfig tap0 192.168.100.1 up
./start.sh
```

Guest network settings and optional NAT are in `doc/NETWORK.txt`. The script changes the
interactive terminal interrupt key from `Ctrl-C` to `Ctrl-]` (`stty intr ^]`), so `Ctrl-C`
is passed to the guest. The original terminal settings are restored on launcher exit.
Menu 1 or 2 returns the QEMU process exit status; typing `q` returns success.

## Testing

Run these offline checks from the repository root:

```bash
bash -n start.sh
python3 -m unittest discover -s tests -v
```

The launcher tests use mock QEMU and network commands. They cover menu handling,
missing tap devices, QEMU error propagation and terminal restoration without
starting an ARM guest, modifying host networking or mounting a guest filesystem.
A real boot or chroot still requires the release's root filesystem images, the
listed host packages and the corresponding host configuration.

## Download

Download the latest version of Linux/ARM Emulator at the below webpage:

 * https://github.com/dotnet/coreclr/issues/3805


Archive for keeping the older versions (Thanks to Bruce Hoult)

 * http://hoult.org/coreclr/

## Status

The release notes in `doc/CHANGELOG.txt` end at version 20160610-1300; the emulator
targets Ubuntu 14.04 hosts and QEMU 2.x.

## License

No LICENSE file is included in this repository.
