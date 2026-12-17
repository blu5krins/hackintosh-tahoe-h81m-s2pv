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

OpenCore uses the `MacPro7,1` SMBIOS. The Wi-Fi and Bluetooth entries describe the installed hardware. Their operation under Tahoe has not been verified.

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

## Credits and acknowledgments

- **Acidanthera and the OpenCore contributors** for the bootloader, EFI utilities, drivers, and OpenCanopy resources used by this build. [OpenCorePkg](https://github.com/acidanthera/OpenCorePkg) · [OcBinaryData](https://github.com/acidanthera/OcBinaryData)
- **The Lilu, VirtualSMC, and RestrictEvents maintainers** for the kexts used in this configuration. [Lilu](https://github.com/acidanthera/Lilu) · [VirtualSMC](https://github.com/acidanthera/VirtualSMC) · [RestrictEvents](https://github.com/acidanthera/RestrictEvents)
- **Mieze and the RealtekRTL8111 contributors** for the Ethernet driver used on this PC. [RealtekRTL8111](https://github.com/Mieze/RTL8111_driver_for_OS_X)
- **Dortania's contributors** for the Haswell configuration guide, installer instructions, and prebuilt ACPI tables. [OpenCore Install Guide](https://dortania.github.io/OpenCore-Install-Guide/) · [Prebuilt SSDTs](https://dortania.github.io/Getting-Started-With-ACPI/ssdt-methods/ssdt-prebuilt.html)
- **CorpNewt** for the SMBIOS and plist tools referenced in the installation guide. [GenSMBIOS](https://github.com/corpnewt/GenSMBIOS) · [ProperTree](https://github.com/corpnewt/ProperTree)
- **kodowiec, mhaeuser, vit9696, and the issue participants** for documenting and investigating the Tahoe FileVault failure and sharing the APFS workaround used here. Thanks also to **u/tetenc555** and the r/hackintosh community for sharing and testing the same workaround. [Acidanthera issue #2499](https://github.com/acidanthera/bugtracker/issues/2499) · [r/hackintosh discussion](https://www.reddit.com/r/hackintosh/comments/1mc8g1p/after_updating_to_macos_tahoe_on_login_screen_it/)
- **The GNU GRUB developers** for the bootloader and manual used in the dual-boot setup. [GNU GRUB manual](https://www.gnu.org/software/grub/manual/grub/)
- **Apple Support** for the documentation used to prepare a full macOS installer. [Create a bootable macOS installer](https://support.apple.com/en-us/101578)
