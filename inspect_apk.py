#!/usr/bin/env python3
"""Read-only APK inventory and exact-reference comparison."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile

REFERENCE_SHA256 = "e1e2008e305724928f16db980cce2fdea03b6bc4ad3a4747c1ca89c60d7fcd9f"
REFERENCE_LABEL = "Spotify 9.2.8.2987 (user-supplied filename)"


def inspect_apk(path, verify=False):
    path = Path(path)
    with path.open("rb") as stream:
        digest = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    sha = digest.hexdigest()
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if "AndroidManifest.xml" not in names:
            raise ValueError("Missing AndroidManifest.xml; not a standalone APK")
        dex = sorted(n for n in names if re.fullmatch(r"classes(?:[0-9]+)?\.dex", n))
        abis = sorted({n.split("/")[1] for n in names if re.fullmatch(r"lib/[^/]+/[^/]+\.so", n)})
        if verify:
            bad = archive.testzip()
            if bad is not None:
                raise ValueError(f"ZIP CRC validation failed: {bad}")
    return {
        "filename": path.name,
        "size_bytes": path.stat().st_size,
        "sha256": sha,
        "archive_entries": len(names),
        "dex_count": len(dex),
        "architectures": abis,
        "manifest_present": True,
        "zip_crc_checked": verify,
        "reference": REFERENCE_LABEL,
        "reference_match": sha == REFERENCE_SHA256,
        "signature_verified": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path)
    parser.add_argument("--verify", action="store_true", help="Check ZIP CRC integrity; not APK signing identity")
    parser.add_argument("--require-reference", action="store_true", help="Exit 2 if the input differs from the reference")
    args = parser.parse_args()
    try:
        result = inspect_apk(args.apk, args.verify)
    except (OSError, ValueError, zipfile.BadZipFile, RuntimeError) as error:
        print(f"Inspection failed: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 2 if args.require_reference and not result["reference_match"] else 0


if __name__ == "__main__":
    sys.exit(main())
