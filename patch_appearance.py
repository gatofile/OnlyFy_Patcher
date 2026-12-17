#!/usr/bin/env python3
"""OnlyFy Patcher 0.2.0: exact-reference, resource-only appearance edits."""
import argparse
import copy
import hashlib
from pathlib import Path
import shutil
import struct
import sys
import tempfile
import zipfile

REFERENCE = "e1e2008e305724928f16db980cce2fdea03b6bc4ad3a4747c1ca89c60d7fcd9f"
TABLE = "resources.arsc"
ICON = "res/drawable/ic_launcher_renaissance_foreground.xml"
# Verified offsets in the exact reference resource table, grouped by original ARGB.
ACCENTS = {
    0xff1ed760: (35603228,35603276,35603516,35603628,35603708,35603916,35603964,35604364,35604412,35609532,35609740,35609788,35610188,35610236),
    0xff3be477: (35603724,35609548),
    0xff1abc54: (35603740,35603772,35609564,35609596),
    0xff169f47: (35604092,35609916),
    0xff127e38: (35604140,35609964),
    0xff12833a: (35609052,),
    0xff0e642d: (35609100,),
    0xff159542: (35609340,),
    0xff107434: (35609452,),
}
PALETTES = {
    "blue": (0x00aff0,0x52ceff,0x0096d0,0x007eae,0x00658f,0x006e98,0x00547a,0x0075a0,0x005e85),
    "purple": (0xb39aff,0xd0bfff,0x9780e0,0x7256c1,0x6045a4,0x6246aa,0x4d338a,0x694bb4,0x563c98),
    "pink": (0xff86bf,0xffb3d6,0xe36ca5,0xb64c81,0x993968,0x9d3e6e,0x823052,0xab4376,0x90345e),
}

def patch_word(data, offset, expected, replacement):
    if struct.unpack_from("<I", data, offset)[0] != expected:
        raise ValueError(f"Unexpected resource at {offset}; refusing to patch")
    struct.pack_into("<I", data, offset, replacement)

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def patch(source, target, accent=None, amoled=False, icon=None):
    source, target = Path(source), Path(target)
    if source.resolve() == target.resolve() or target.exists():
        raise ValueError("Choose a new output file; original APK will never be overwritten")
    if not (accent or amoled or icon):
        raise ValueError("Select at least one appearance patch")
    if digest(source) != REFERENCE:
        raise ValueError("Unsupported input hash; only the exact 9.2.8.2987 reference is supported")
    changes = {}
    with zipfile.ZipFile(source) as original:
        if accent or amoled:
            data = bytearray(original.read(TABLE))
            if accent:
                for (old, offsets), rgb in zip(ACCENTS.items(), PALETTES[accent]):
                    for offset in offsets:
                        patch_word(data, offset, old, 0xff000000 | rgb)
            if amoled:
                for offset in (35603308, 35609996):
                    patch_word(data, offset, 0xff121212, 0xff000000)
            changes[TABLE] = data
        if icon:
            data = bytearray(original.read(ICON))
            patch_word(data, 1620, 0xff1ed760, 0xff000000 | PALETTES[icon][0])
            changes[ICON] = data
        with tempfile.TemporaryDirectory(dir=target.parent) as temp:
            built = Path(temp) / "output.apk"
            with zipfile.ZipFile(built, "w", allowZip64=False) as out:
                for entry in original.infolist():
                    name = entry.filename
                    if name in changes:
                        out.writestr(copy.copy(entry), changes[name])
                    else:
                        with original.open(entry) as src, out.open(copy.copy(entry), "w") as dst:
                            shutil.copyfileobj(src, dst, 1024 * 1024)
            with zipfile.ZipFile(built) as check:
                if original.namelist() != check.namelist() or check.testzip() is not None:
                    raise ValueError("Archive verification failed")
                for entry in original.infolist():
                    other = check.getinfo(entry.filename)
                    if entry.filename not in changes and (entry.CRC, entry.file_size) != (other.CRC, other.file_size):
                        raise ValueError(f"Unexpected modification: {entry.filename}")
                for name, data in changes.items():
                    if check.read(name) != data:
                        raise ValueError(f"Patch verification failed: {name}")
            # Never overwrite an existing output, including one created during processing.
            with target.open("xb") as dst:
                with built.open("rb") as src:
                    shutil.copyfileobj(src, dst, 1024 * 1024)
    return list(changes)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path, help="New unsigned APK path")
    parser.add_argument("--accent", choices=PALETTES)
    parser.add_argument("--amoled", action="store_true")
    parser.add_argument("--icon", choices=PALETTES)
    args = parser.parse_args()
    try:
        changed = patch(args.input, args.output, args.accent, args.amoled, args.icon)
    except (OSError, ValueError, zipfile.BadZipFile, RuntimeError) as e:
        print(f"Patch failed: {e}", file=sys.stderr)
        return 1
    print("Resource files changed:", ", ".join(changed))
    print("Unsigned output:", args.output)
    print("Requires zipalign and signing with your own key before installation.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
