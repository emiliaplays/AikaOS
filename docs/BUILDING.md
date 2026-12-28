# Build AikaOS from source

## Reference environment

The published **AikaOS 11.1** release image, `aikaos-11.1-stable-x86_64.iso`, was built by the [release workflow](../.github/workflows/build-release-image.yml) in a disposable `archlinux:base-devel` container on Arch Linux x86_64 with Archiso, then packaged with `grub-mkrescue`. Native Arch Linux, an Arch VM or an equivalent privileged Arch container is the supported environment for this procedure.

Use a Linux filesystem for the checkout so symbolic links and executable modes are preserved. Do not build directly from an NTFS checkout with text placeholders in place of symbolic links; the build script stops in that case.

Install the build tools on the Arch build machine:

```sh
sudo pacman -Syu --needed archiso grub xorriso squashfs-tools mtools dosfstools ttf-dejavu python git
git clone https://github.com/emiliaplays/AikaOS.git
cd AikaOS
```

The build uses a fresh `build/` directory and writes the final image and checksums to `out/`. If `build/` already exists, the script stops; rename or remove your own previous build directory deliberately before starting again. Allow enough space for packages, the expanded root filesystem, and intermediate/final ISOs; the original build VM used an 80 GB virtual disk.

## Build the stable 11.1 image

The stable image includes the offline Calamares installer. Install the Calamares package's `depends` and `makedepends` from [`packages/calamares/PKGBUILD`](../packages/calamares/PKGBUILD) plus `python-yaml` and `python-jsonschema`, then build the package as a regular user and the image as root:

```sh
bash scripts/build-packages.sh
python3 tests/test-installer-guard.py
python3 scripts/validate-installer.py --upstream out/package-build/calamares/src/calamares
sudo env AIKAOS_INSTALLER=1 AIKAOS_CHANNEL=stable bash scripts/build.sh
```

The result is `out/aikaos-11.1-stable-x86_64.iso` with a SHA-256 sidecar, `build-manifest.json`, `packages.x86_64.txt` and the build check reports. This is the same sequence the release workflow runs. See [installer development](INSTALLER.md) for the development channel and VM acceptance criteria, and [RELEASING.md](RELEASING.md) for candidate verification and publication.

## Build the live-only image

Without installer options, the script builds the live-only development image `out/aikaos-11.1-x86_64-grub.iso`, the format of the historical Beta 1 download:

```sh
sudo bash scripts/build.sh
```

## What the recipe does

1. Runs Archiso using the checked-in profile to install packages and prepare a staged ISO tree. Installer builds add the locally built Calamares package from `out/localrepo/` for this step only.
2. Applies the live customization hook, locale generation, account ownership, and AikaOS identity.
3. Packs the root filesystem with Zstandard and updates its SHA-512 checksum.
4. Generates DejaVu GRUB fonts and replaces the intermediate boot arrangement with the Aika GRUB theme.
5. Creates a BIOS/UEFI hybrid ISO using `grub-mkrescue` and writes a SHA-256 file.

The intermediate Archiso ISO is not the final download.

## Release fidelity

The published 11.1 ISO is the exact image that passed final acceptance. Its SHA-256, size and source commit are recorded in [`releases/11.1/build-manifest.json`](../releases/11.1/build-manifest.json), and the acceptance report is [RELEASE_VALIDATION.md](RELEASE_VALIDATION.md).

This is not a byte-reproducible build. Arch repositories roll forward, package versions can change, and filesystem/ISO timestamps differ. Compare behavior and package inventory, not the SHA-256, with the published release.

The historical 11.1 Beta 1 live image remains unchanged; its metadata is preserved in [`releases/11.1-beta.1/`](../releases/11.1-beta.1/). A full clean live build of commit `a631d6040233b7c05e7c5e6f30b496e4c5f2c4d4` succeeded on 2026-11-01 with Archiso 92 and booted through UEFI into KDE Plasma in QEMU. The Beta 1 root filesystem was updated in its existing ISO allocation during development; a fresh build from this repository creates a new image normally and does not need that development-only patching process.

## Layout

| Path | Purpose |
| --- | --- |
| `profile/` | Archiso profile and live filesystem overlay |
| `assets/branding/` | Selected mascot, desktop and lock-screen artwork |
| `assets/grub/` | GRUB background, theme and configuration |
| `assets/fastfetch/` | Main, compact and full-character configurations |
| `installer/` | Calamares configuration, branding and the guarded AikaOS setup module |
| `packages/calamares/` | Pinned Calamares package recipe |
| `scripts/apply-branding.py` | Regenerates branding overlay files from the assets |
| `scripts/build-packages.sh` | Builds the Calamares package into `out/localrepo/` |
| `scripts/build.sh` | Reference Archiso plus GRUB packaging procedure |
| `scripts/validate.py` | Static checks run locally and in CI |
| `releases/11.1/` | Published 11.1 metadata, package inventory and provenance bundle |
| `releases/11.1-beta.1/` | Historical Beta 1 metadata and package inventory |

The branding generator is optional: the generated overlay is already checked in. After asset changes, run `python3 scripts/apply-branding.py` before a new build and review the diff.
