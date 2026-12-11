#!/usr/bin/env python3
"""Extract a ZIP archive into a directory."""

import argparse
import ntpath
from pathlib import Path
import stat
import zipfile


def unzip(archive, destination):
    """Extract archive into destination, rejecting unsafe member paths."""
    destination = Path(destination).resolve()
    with zipfile.ZipFile(archive) as zipped:
        for member in zipped.infolist():
            name = member.filename
            if (
                name.startswith("/")
                or "\\" in name
                or ntpath.splitdrive(name)[0]
                or ".." in name.split("/")
                or stat.S_ISLNK(member.external_attr >> 16)
                or not (destination / name).resolve().is_relative_to(destination)
            ):
                raise ValueError(f"Unsafe ZIP member: {name!r}")
        zipped.extractall(destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", help="ZIP archive to extract")
    parser.add_argument("destination", help="directory to extract into")
    args = parser.parse_args()
    try:
        unzip(args.archive, args.destination)
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
