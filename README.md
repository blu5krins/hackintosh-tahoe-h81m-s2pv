# macOS Tahoe di Gigabyte H81M-S2PV

Konfigurasi OpenCore **1.0.5** untuk macOS Tahoe **26.3 (25D125)** dan dual boot Windows 10. Snapshot ini berasal dari konfigurasi yang dipasang ke EFI internal pada 15 Desember 2026. Setelah pemasangan, hash konfigurasi dan driver APFS di partisi EFI internal dicocokkan dengan sumbernya.

| Komponen | Konfigurasi |
| --- | --- |
| Motherboard | Gigabyte H81M-S2PV, BIOS F2 |
| CPU | Intel Core i5-4690 (Haswell) |
| GPU | AMD Radeon RX 5700 XT |
| SMBIOS | MacPro7,1 |
| Boot | GRUB UEFI, Windows sebagai pilihan awal, OpenCore untuk Tahoe |

## Perbaikan FileVault

Gejalanya adalah kata sandi yang valid saat diverifikasi dari Recovery ditolak di layar unlock sebelum boot. Snapshot ini memakai `apfs_aligned.efi` sebagai driver aktif pertama di `UEFI → Drivers` dan mengatur `UEFI → APFS → EnableJumpstart` ke `false`. Gunakan konfigurasi dan driver tersebut pada EFI yang benar-benar dijalankan. Snapshot ini juga mempertahankan `OpenUsbKbDxe.efi`, `KeySupport=false`, dan `HashServices=true` dari pengaturan yang sudah terpasang. [Laporan FileVault Tahoe di Acidanthera](https://github.com/acidanthera/bugtracker/issues/2499)

SHA-256 driver yang diverifikasi

```text
1663fa54103cf808b45fda3f0385626d1f1899a9ed8258d21a827db4426ed408
```

## Rakit EFI

Gunakan salinan EFI dari instalasi tersebut sebagai folder sumber. Untuk menyiapkan sumber dari rilis upstream, gunakan susunan `EFI/BOOT` dan `EFI/OC` serta komponen berikut.

| Komponen | Sumber |
| --- | --- |
| `BOOTx64.efi`, `OpenCore.efi`, `OpenRuntime.efi`, `ResetNvramEntry.efi`, `OpenCanopy.efi`, `OpenUsbKbDxe.efi`, `OpenShell.efi`, `ocvalidate` | [OpenCore 1.0.5 RELEASE, X64](https://github.com/acidanthera/OpenCorePkg/releases/tag/1.0.5) |
| `apfs_aligned.efi`, `HfsPlus.efi`, sumber daya OpenCanopy di `OC/Resources` | [OcBinaryData](https://github.com/acidanthera/OcBinaryData) |
| `Lilu.kext` 1.7.1 | [Lilu](https://github.com/acidanthera/Lilu/releases) |
| `VirtualSMC.kext` dan `SMCProcessor.kext` 1.3.7 | [VirtualSMC](https://github.com/acidanthera/VirtualSMC/releases) |
| `RestrictEvents.kext` 1.1.6 | [RestrictEvents](https://github.com/acidanthera/RestrictEvents/releases) |
| `RealtekRTL8111.kext` 2.5.0 | [RealtekRTL8111](https://github.com/Mieze/RTL8111_driver_for_OS_X/releases) |
| `SSDT-EC-DESKTOP.aml`, `SSDT-PLUG-DRTNIA.aml` | [ACPI prebuilt Dortania](https://dortania.github.io/Getting-Started-With-ACPI/ssdt-methods/ssdt-prebuilt.html) |

Letakkan driver di `OC/Drivers`, kext di `OC/Kexts`, AML di `OC/ACPI`, dan OpenShell di `OC/Tools`. Jalankan dengan Python 3 dari direktori repo.

```powershell
python build_efi.py "path\ke\EFI" --identity-config "path\privat\config.plist"
```

Gunakan `--apfs-driver` atau `--usb-driver` jika kedua driver itu disimpan di luar folder sumber. Gunakan konfigurasi privat mesin ini sebagai sumber identitas agar hasil rakitan memakai nilai SMBIOS yang sama. Hasilnya ada di `build/EFI`. Validasi `build/EFI/OC/config.plist` dengan `ocvalidate` dari OpenCore 1.0.5 sebelum memakainya.

Repo ini menyediakan konfigurasi, perakit EFI, dan contoh menu GRUB. Unduh komponen EFI dari sumber masing-masing atau pakai salinan lokal yang sudah diverifikasi. Simpan identitas SMBIOS dan hasil build di luar commit.

## Menu dual boot

Gunakan `GRUB/grub.cfg` dengan instalasi GRUB UEFI yang sudah ada. Entri Tahoe mencari penanda `/EFI/TAHOE-INTERNAL.TAG` di partisi EFI internal lalu membuka `/EFI/BOOT/BOOTX64.EFI`. Simpan penanda tersebut hanya di EFI internal yang dituju. Entri Windows membuka Windows Boot Manager dan terpilih otomatis setelah delapan detik.

Validasi repo dilakukan dari Windows. Pengujian boot Tahoe dan unlock FileVault tidak diulang saat repo ini dibuat.
