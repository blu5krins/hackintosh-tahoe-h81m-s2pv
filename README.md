# Hackintosh Tahoe H81M-S2PV

OpenCore **1.0.5** configuration for dual-booting macOS Tahoe **26.3 (25D125)** and Windows 10 Pro on a Gigabyte H81M-S2PV. This snapshot comes from the configuration installed on the internal EFI System Partition on December 15, 2026. After installation, the configuration and APFS driver on that partition matched their source files by SHA-256.

[Start with the step-by-step installation guide](INSTALL.md) for a fresh installation, including USB preparation, FileVault verification, and dual boot.

## PC specifications

| Component | Installed hardware |
| --- | --- |
| Motherboard | Gigabyte H81M-S2PV with BIOS F2 |
| CPU | Intel Core i5-4690 (Haswell), 4 cores and 4 threads, 3.50 GHz base clock |
| Memory | 16 GB DDR3-1600 (2 × 8 GB) |
| Graphics | AMD Radeon RX 5700 XT |
| macOS drive | Seagate 1 TB HDD (ST1000DM003-1ER162), with a 151.37 GiB APFS partition for Tahoe |
| Windows drive | MidasForce 256 GB SSD |
| Additional drives | Two Seagate 500 GB HDDs (ST3500312CS and ST500DM002-1BD142) |
| Ethernet | Realtek PCIe Gigabit Ethernet |
| Wi-Fi adapter | TP-Link USB (2357:0111) |
| Bluetooth adapter | Realtek USB (0BDA:8771) |

OpenCore uses the `MacPro7,1` SMBIOS.

## Benchmarks

These results are Windows 10 Pro baselines from the same PC. Tahoe performance has not been measured.

| Test | Result | Test conditions |
| --- | --- | --- |
| Intel Core i5-4690 LZMA benchmark | 14,949 MIPS overall, 15,554 MIPS compression, 14,344 MIPS decompression | 7-Zip 26.04 x86, four threads, one pass with 4, 8, and 16 MiB dictionaries, December 17, 2026 |
| RX 5700 XT WebGL 2 rendering check | 0 mismatched pixels across 24 frames in 1.092 s | 1920 × 1080, Microsoft Edge headless, ANGLE Direct3D 11, Radeon driver 32.0.21045.29003, December 15, 2026 |

The CPU figures are the average compression and decompression ratings and the combined rating printed by `7zr.exe b 1 -mmt=4 -md=24`. [7-Zip benchmark methodology](https://www.7-cpu.com/)

The graphics test uploaded a known pattern, rendered it through a shader, and read the pixels back for comparison. The elapsed time covers pattern generation, rendering, readback, and verification. Gaming frame rate, video decoding, and full VRAM coverage remain unmeasured.

## Known issues and unverified features

| Area | Status |
| --- | --- |
| Tahoe graphics | Small black and white squares appeared over the desktop, including areas outside the YouTube video. The issue did not appear in the Windows desktop capture or the short graphics check above. The cause is unresolved, and Metal acceleration under Tahoe has not been verified. |
| USB ports | A board-specific USB map has not been completed. `USBToolBox.kext` and `XhciPortLimit` are disabled in this snapshot. |
| Wireless | The TP-Link USB Wi-Fi adapter and Realtek USB Bluetooth adapter are present, but their operation under Tahoe has not been verified. |
| Audio | `AppleALC.kext` is disabled. Onboard audio under Tahoe has not been verified. |
| Storage responsiveness | App launches were reported as slow on the Tahoe HDD. There are no timed launch or disk throughput measurements for Tahoe. |

## FileVault preboot fix

The preboot unlock screen rejected a password that Recovery had verified against the APFS volume. This configuration loads `apfs_aligned.efi` as the first enabled entry under `UEFI → Drivers` and sets `UEFI → APFS → EnableJumpstart` to `false`. Apply both settings to the EFI that boots Tahoe. The snapshot also retains the installed keyboard and firmware settings, including `OpenUsbKbDxe.efi`, `KeySupport=false`, and `HashServices=true`. [Acidanthera's Tahoe FileVault issue](https://github.com/acidanthera/bugtracker/issues/2499)

The verified driver has the following SHA-256 hash.

```text
1663fa54103cf808b45fda3f0385626d1f1899a9ed8258d21a827db4426ed408
```

## Build the EFI directory

Use an existing copy of the EFI as the source directory. If assembling the source from upstream releases, use the `EFI/BOOT` and `EFI/OC` layout with these components.

| Component | Source |
| --- | --- |
| `BOOTx64.efi`, `OpenCore.efi`, `OpenRuntime.efi`, `ResetNvramEntry.efi`, `OpenCanopy.efi`, `OpenUsbKbDxe.efi`, `OpenShell.efi`, `ocvalidate` | [OpenCore 1.0.5 RELEASE, X64](https://github.com/acidanthera/OpenCorePkg/releases/tag/1.0.5) |
| `apfs_aligned.efi`, `HfsPlus.efi`, OpenCanopy resources in `OC/Resources` | [OcBinaryData](https://github.com/acidanthera/OcBinaryData) |
| `Lilu.kext` 1.7.1 | [Lilu](https://github.com/acidanthera/Lilu/releases) |
| `VirtualSMC.kext` and `SMCProcessor.kext` 1.3.7 | [VirtualSMC](https://github.com/acidanthera/VirtualSMC/releases) |
| `RestrictEvents.kext` 1.1.6 | [RestrictEvents](https://github.com/acidanthera/RestrictEvents/releases) |
| `RealtekRTL8111.kext` 2.5.0 | [RealtekRTL8111](https://github.com/Mieze/RTL8111_driver_for_OS_X/releases) |
| `SSDT-EC-DESKTOP.aml`, `SSDT-PLUG-DRTNIA.aml` | [Dortania's prebuilt SSDTs](https://dortania.github.io/Getting-Started-With-ACPI/ssdt-methods/ssdt-prebuilt.html) |

Place drivers in `OC/Drivers`, kexts in `OC/Kexts`, AML files in `OC/ACPI`, and OpenShell in `OC/Tools`. Run the build script with Python 3 from the repository root.

```powershell
python build_efi.py "path\to\EFI" --identity-config "private\config.plist"
```

Use `--apfs-driver` or `--usb-driver` when those drivers are stored outside the source directory. Pass the machine's private configuration to preserve its SMBIOS identity. The script writes the result to `build/EFI`. Before using it, validate `build/EFI/OC/config.plist` with `ocvalidate` from OpenCore 1.0.5.

Keep private identity values and build output outside Git. Use the upstream releases or verified local copies for EFI binaries and kexts.

## Dual-boot menu

Use `GRUB/grub.cfg` with the existing GRUB UEFI installation. The Tahoe entry looks for `/EFI/TAHOE-INTERNAL.TAG` on the internal EFI System Partition, then launches OpenCore through `/EFI/BOOT/BOOTX64.EFI`. Keep the marker on the intended internal EFI partition only. The Windows entry opens Windows Boot Manager and is selected automatically after eight seconds.

The repository configuration was validated from Windows with `ocvalidate` 1.0.5. Tahoe boot and FileVault unlock were not retested during repository preparation.

## macOS screenshots

Screenshots captured directly in macOS Tahoe will be uploaded here as soon as possible to show the system running on the Gigabyte H81M-S2PV.

## Contributing

Feel free to improve the documentation and build scripts or submit a pull request. Hardware test results and fixes for the [known issues](#known-issues-and-unverified-features) are especially welcome. Include your motherboard and BIOS version, macOS build, OpenCore version, and the steps needed to reproduce the result. Remove SMBIOS identifiers, MAC addresses, passwords, and recovery keys before sharing configurations or logs.

## License

The original documentation and `build_efi.py` are available under the [MIT License](LICENSE). Redistribution terms for the adapted `OpenCore/config.plist` are unconfirmed. The upstream tools, drivers, and kexts have their own terms.

## Credits and acknowledgments

- **PreDexine** for the Haswell Tahoe OpenCore configuration used as a starting point for this build. [Hackintosh-Tahoe-Haswell](https://github.com/PreDexine/Hackintosh-Tahoe-Haswell)
- **Acidanthera and the OpenCore contributors** for the bootloader, EFI utilities, drivers, and OpenCanopy resources used by this build. [OpenCorePkg](https://github.com/acidanthera/OpenCorePkg) · [OcBinaryData](https://github.com/acidanthera/OcBinaryData)
- **The Lilu, VirtualSMC, and RestrictEvents maintainers** for the kexts used in this configuration. [Lilu](https://github.com/acidanthera/Lilu) · [VirtualSMC](https://github.com/acidanthera/VirtualSMC) · [RestrictEvents](https://github.com/acidanthera/RestrictEvents)
- **Mieze and the RealtekRTL8111 contributors** for the Ethernet driver used on this PC. [RealtekRTL8111](https://github.com/Mieze/RTL8111_driver_for_OS_X)
- **Dortania's contributors** for the Haswell configuration guide, installer instructions, and prebuilt ACPI tables. [OpenCore Install Guide](https://dortania.github.io/OpenCore-Install-Guide/) · [Prebuilt SSDTs](https://dortania.github.io/Getting-Started-With-ACPI/ssdt-methods/ssdt-prebuilt.html)
- **CorpNewt** for the SMBIOS and plist tools referenced in the installation guide. [GenSMBIOS](https://github.com/corpnewt/GenSMBIOS) · [ProperTree](https://github.com/corpnewt/ProperTree)
- **kodowiec, mhaeuser, vit9696, and the issue participants** for documenting and investigating the Tahoe FileVault failure and sharing the APFS workaround used here. Thanks also to **u/tetenc555** and the r/hackintosh community for sharing and testing the same workaround. [Acidanthera issue #2499](https://github.com/acidanthera/bugtracker/issues/2499) · [r/hackintosh discussion](https://www.reddit.com/r/hackintosh/comments/1mc8g1p/after_updating_to_macos_tahoe_on_login_screen_it/)
- **The GNU GRUB developers** for the bootloader and manual used in the dual-boot setup. [GNU GRUB manual](https://www.gnu.org/software/grub/manual/grub/)
- **Apple Support** for the documentation used to prepare a full macOS installer. [Create a bootable macOS installer](https://support.apple.com/en-us/101578)
