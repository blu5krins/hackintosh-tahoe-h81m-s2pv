# Install macOS Tahoe on the Gigabyte H81M-S2PV

This guide starts from a Windows PC and uses the repository's OpenCore 1.0.5 configuration. The reference build is Tahoe 26.3 (25D125). Apple's online Recovery service can offer a newer Tahoe build. To reproduce the reference build, use a full installer for that specific version if you already have access to one.

## 1. Prepare the PC and downloads

1. Back up important data and record the model and capacity of the Windows disk and the intended Tahoe disk. A separate empty disk is the simplest target for a first installation. On the reference PC, Tahoe shares a 1 TB Seagate disk with an existing data partition, so only the designated Tahoe partition may be erased.
2. Prepare an empty 16–32 GB USB drive, a wired keyboard connected to a rear USB port, and wired Ethernet for online Recovery. Connect the display to the Radeon RX 5700 XT.
3. Install Python 3, download this repository, and extract the X64 files from the OpenCore 1.0.5 release. Gather the other drivers, kexts, ACPI tables, and OpenCanopy resources in the README's component table. [EFI component list](README.md#build-the-efi-directory)

## 2. Assemble OpenCore

1. In a working folder, create a source `EFI` directory containing `BOOT` and `OC`. Use the OpenCore release as the base and place each additional component in the directory listed in the README. Put `apfs_aligned.efi` in `OC/Drivers`. The build script checks its hash against the reference driver.
2. Copy `OpenCore/config.plist` from the repository to `local/identity.plist` in your checkout. On a new machine, use GenSMBIOS to generate a fresh `MacPro7,1` identity. In ProperTree, set `PlatformInfo → Generic` values `SystemSerialNumber`, `MLB`, and `SystemUUID` from that identity. Set `ROM` as six bytes of plist data, for example from the machine's own Ethernet MAC address. Keep the private plist outside version control. If rebuilding an existing EFI, pass its private configuration to preserve the same identity. [GenSMBIOS](https://github.com/corpnewt/GenSMBIOS) · [ProperTree](https://github.com/corpnewt/ProperTree)
3. From the repository root, build the EFI. Substitute the actual paths for your source directory and OpenCore release.

   ```powershell
   python .\build_efi.py "C:\Tahoe\source\EFI" --identity-config ".\local\identity.plist"
   & "C:\Tahoe\OpenCore-1.0.5-RELEASE\Utilities\ocvalidate\ocvalidate.exe" ".\build\EFI\OC\config.plist"
   ```

4. Confirm that `ocvalidate` reports no issues. In the output plist, verify that `apfs_aligned.efi` is enabled and `UEFI → APFS → EnableJumpstart` is `false`. Copy the resulting `build/EFI` directory as a unit so the configuration and drivers stay together.

## 3. Create the installer USB

### From Windows with online Recovery

1. In Disk Management, identify the USB by its model and capacity. Prepare it with a GPT partition table and a FAT32 partition using the Windows installer preparation guide. Formatting erases the selected USB volume. [Dortania's Windows USB guide](https://dortania.github.io/OpenCore-Install-Guide/installer-guide/windows-install.html)
2. Open PowerShell in `Utilities\macrecovery` from OpenCorePkg and run the Tahoe command from the upstream recovery list. [OpenCorePkg recovery commands](https://github.com/acidanthera/OpenCorePkg/blob/master/Utilities/macrecovery/recovery_urls.txt)

   ```powershell
   python .\macrecovery.py -b Mac-CFF7D910A743CAAF -m 00000000000000000 -os latest download
   ```

3. Copy the downloaded `com.apple.recovery.boot` folder to the USB root. It should contain both the recovery disk image and its matching chunklist. Copy `build/EFI` to the USB root beside it. The boot file should be at `EFI/BOOT/BOOTx64.efi` on the USB. Connect Ethernet before launching Recovery so it can download the installation files.

### From macOS with a full installer

If you have access to a Mac with `Install macOS Tahoe.app`, use Apple's `createinstallmedia` procedure. Then mount the USB's EFI System Partition and copy `build/EFI` to it. The installer volume and the EFI System Partition are separate. [Apple's bootable installer guide](https://support.apple.com/en-us/101578)

## 4. Boot the installer and select the target

1. In firmware setup, choose UEFI boot. Disable Fast Boot and firmware Secure Boot if those options are present. Use AHCI for a fresh SATA setup. If Windows is already installed using a different SATA mode, confirm it can boot in AHCI before switching. Leave the initial graphics output on the Radeon if the firmware offers that setting. [Dortania's Haswell firmware settings](https://dortania.github.io/OpenCore-Install-Guide/config.plist/haswell.html#intel-bios-settings)
2. Open the Gigabyte boot menu with **F12** and select the UEFI entry for the USB. In OpenCore, select Recovery or **Install macOS Tahoe**. Press **Space** in the picker if you need to reveal auxiliary boot entries.
3. Open Disk Utility and choose **View → Show All Devices**. For a dedicated empty drive, select the confirmed drive and erase it as **APFS** with **GUID Partition Map**. For a disk shared with existing data, select only the prepared Tahoe target partition. If the target partition cannot be identified by name and capacity, stop before erasing anything. [Apple's Disk Utility guide](https://support.apple.com/en-au/guide/disk-utility/dskutl14079/mac)
4. Quit Disk Utility and install Tahoe on the APFS target. After each installer restart, boot through OpenCore again and select the internal **macOS Installer** entry while it appears. When installation finishes, select the Tahoe volume and complete Setup Assistant.

## 5. Install the internal EFI and verify FileVault

1. From Tahoe, run `diskutil list` and identify the EFI System Partition on the Tahoe drive. Mount that confirmed partition with `sudo diskutil mount diskXsY`, replacing `diskXsY` with its actual identifier. Use `diskutil info diskXsY` to check its mount point.
2. Back up the existing EFI directory. Copy the validated `BOOT` and `OC` directories into the internal `EFI` folder. Keep any existing `Microsoft` and `GRUB` directories. Test the internal OpenCore boot with the USB removed before changing the default boot order.
3. Confirm that the internal EFI contains `EFI/OC/Drivers/apfs_aligned.efi` and that its active configuration has APFS Jumpstart disabled. If FileVault is already active, test a cold boot and unlock the volume with your normal login password. If you plan to enable FileVault on a fresh install, first verify the internal boot, save the recovery key securely, and then test an encrypted cold boot. Run `fdesetup status` from Tahoe to check whether FileVault is active. [Reference FileVault configuration](README.md#filevault-preboot-fix)
4. If the preboot screen rejects a valid password, use the known-good installer USB to enter Recovery. Check that the booted EFI includes the APFS driver and configuration as a pair before changing passwords or touching partitions.

## 6. Configure dual boot

The firmware boot menu can select **Windows Boot Manager** or internal OpenCore independently. For the reference system's eight-second GRUB menu, use the following setup after both entries boot on their own.

1. From a Linux live system started in UEFI mode, identify the Tahoe EFI System Partition with `lsblk -o NAME,SIZE,FSTYPE,MODEL,PARTTYPE,MOUNTPOINTS` and mount the confirmed partition at `/mnt/tahoe-esp`. The live environment needs the x86-64 EFI GRUB utilities.
2. With that EFI partition mounted, run the commands below from the repository root. The EFI install creates a separate GRUB loader. It uses a dedicated bootloader ID so OpenCore retains the standard `EFI/BOOT/BOOTX64.EFI` path. [GNU GRUB installer manual](https://www.gnu.org/software/grub/manual/grub/html_node/Installing-GRUB-using-grub_002dinstall.html)

   ```bash
   sudo grub-install --target=x86_64-efi --efi-directory=/mnt/tahoe-esp \
     --boot-directory=/mnt/tahoe-esp/boot --bootloader-id=GRUB
   sudo install -m 0644 GRUB/grub.cfg /mnt/tahoe-esp/boot/grub/grub.cfg
   sudo touch /mnt/tahoe-esp/EFI/TAHOE-INTERNAL.TAG
   ```

3. Test **Windows 10** and **macOS Tahoe (OpenCore)** from GRUB, then place the GRUB entry first in the firmware boot order if you want this menu at startup. Keep Windows Boot Manager available from **F12** as a direct way back into Windows.

The repository snapshot and EFI build were validated with `ocvalidate` 1.0.5. The fresh-install walkthrough was documented separately from that validation.
