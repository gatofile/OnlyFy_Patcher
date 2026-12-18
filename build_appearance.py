#!/usr/bin/env python3
"""Build a versioned cosmetic-only test APK from the supported reference."""
import argparse
import copy
import hashlib
from pathlib import Path
import shutil
import struct
import tempfile
import zipfile

from patch_appearance import patch
from clone_identity import modify_manifest
from refine_theme import COLORS, word

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    parser.add_argument("--version-code", type=int, required=True)
    args = parser.parse_args()
    if not 149442991 <= args.version_code <= 2100000000:
        parser.error("Use a new Android version code between 149442991 and 2100000000")
    if args.target.exists():
        raise FileExistsError(args.target)

    with tempfile.TemporaryDirectory() as work:
        themed = Path(work) / "themed.apk"
        patch(args.source, themed, accent="blue", amoled=True, icon="blue")
        with zipfile.ZipFile(themed) as previous:
            manifest, _ = modify_manifest(previous.read("AndroidManifest.xml"))
            manifest = bytearray(manifest)
            word(manifest, 63548, 149442989, args.version_code)
            colors = bytearray(previous.read("resources.arsc"))
            for offset, (old, new) in COLORS.items():
                word(colors, offset, old, new)
            changes = {"AndroidManifest.xml": manifest, "resources.arsc": colors}
            with zipfile.ZipFile(args.target, "x", allowZip64=False) as output:
                for entry in previous.infolist():
                    if entry.filename in changes:
                        output.writestr(copy.copy(entry), changes[entry.filename])
                    else:
                        with previous.open(entry) as src, output.open(copy.copy(entry), "w") as dst:
                            shutil.copyfileobj(src, dst, 1024 * 1024)
            with zipfile.ZipFile(args.target) as output, zipfile.ZipFile(args.source) as original:
                if output.testzip() is not None or output.namelist() != original.namelist():
                    raise ValueError("Archive verification failed")
                allowed = {"AndroidManifest.xml", "resources.arsc", "res/drawable/ic_launcher_renaissance_foreground.xml"}
                for entry in original.infolist():
                    name = entry.filename
                    if name not in allowed:
                        if hashlib.sha256(original.read(name)).digest() != hashlib.sha256(output.read(name)).digest():
                            raise ValueError(f"Unexpected modification: {name}")
                for name, value in changes.items():
                    if output.read(name) != value:
                        raise ValueError(f"Appearance verification failed: {name}")
    print("Validated unsigned cosmetic APK:", args.target)

if __name__ == "__main__":
    main()
