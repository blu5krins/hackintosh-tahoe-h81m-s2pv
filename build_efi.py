"""Assemble an OpenCore EFI directory from local release files."""

import argparse
import hashlib
from pathlib import Path
import plistlib
import shutil


ROOT = Path(__file__).resolve().parent
APFS_SHA256 = "1663fa54103cf808b45fda3f0385626d1f1899a9ed8258d21a827db4426ed408"
IDENTITY_FIELDS = ("SystemSerialNumber", "MLB", "SystemUUID", "ROM")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_efi", type=Path, help="Existing EFI directory with BOOT and OC")
    parser.add_argument("--apfs-driver", type=Path, help="Local apfs_aligned.efi override")
    parser.add_argument("--usb-driver", type=Path, help="Local OpenUsbKbDxe.efi override")
    parser.add_argument("--identity-config", type=Path, required=True,
                        help="Private config.plist containing this machine's SMBIOS identity")
    args = parser.parse_args()

    config = plistlib.loads((ROOT / "OpenCore/config.plist").read_bytes())
    identity = plistlib.loads(args.identity_config.read_bytes())["PlatformInfo"]["Generic"]
    generic = config["PlatformInfo"]["Generic"]
    if identity["SystemProductName"] != generic["SystemProductName"]:
        parser.error("Identity config must use the same SMBIOS model as the template.")
    for field in IDENTITY_FIELDS:
        generic[field] = identity[field]

    assets = {
        Path("BOOT/BOOTx64.efi"): args.source_efi / "BOOT/BOOTx64.efi",
        Path("OC/OpenCore.efi"): args.source_efi / "OC/OpenCore.efi",
        Path("OC/Resources"): args.source_efi / "OC/Resources",
    }
    sections = (
        ("ACPI", config["ACPI"]["Add"], "Path"),
        ("Kexts", config["Kernel"]["Add"], "BundlePath"),
        ("Drivers", config["UEFI"]["Drivers"], "Path"),
        ("Tools", config["Misc"]["Tools"], "Path"),
    )
    for directory, entries, field in sections:
        for entry in entries:
            if entry["Enabled"]:
                path = Path("OC") / directory / entry[field]
                assets[path] = args.source_efi / path

    apfs_path = Path("OC/Drivers/apfs_aligned.efi")
    if args.apfs_driver:
        assets[apfs_path] = args.apfs_driver
    if args.usb_driver:
        assets[Path("OC/Drivers/OpenUsbKbDxe.efi")] = args.usb_driver

    missing = [str(source) for source in assets.values() if not source.exists()]
    if missing:
        parser.error("Missing required EFI components:\n" + "\n".join(missing))
    if hashlib.sha256(assets[apfs_path].read_bytes()).hexdigest() != APFS_SHA256:
        parser.error("apfs_aligned.efi differs from the verified driver for this snapshot.")

    output = ROOT / "build/EFI"
    if output.exists():
        parser.error("build/EFI already exists. Move it aside before building again.")
    output.mkdir(parents=True)
    for relative_path, source in assets.items():
        target = output / relative_path
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.is_dir():
            shutil.copytree(source, target)
        else:
            shutil.copy2(source, target)
    (output / "OC/config.plist").write_bytes(plistlib.dumps(config, sort_keys=False))
    print(output)


if __name__ == "__main__":
    main()
