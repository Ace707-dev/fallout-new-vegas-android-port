"""Print a 32-bit Windows executable's build identity and DLL imports."""

import argparse
import hashlib
from pathlib import Path

import pefile


def print_imports(pe, directory, heading):
    print(f"\n{heading}")
    entries = getattr(pe, directory, ())
    if not entries:
        print("  (none)")
    for entry in sorted(entries, key=lambda item: item.dll.lower()):
        print(entry.dll.decode("ascii", errors="backslashreplace"))
        names = [
            item.name.decode("ascii", errors="backslashreplace")
            if item.name is not None else f"ordinal {item.ordinal}"
            for item in entry.imports
        ]
        for name in sorted(names, key=str.casefold):
            print(f"  {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    args = parser.parse_args()

    try:
        data = args.executable.read_bytes()
        pe = pefile.PE(data=data, fast_load=True)
        if pe.FILE_HEADER.Machine != 0x014C or pe.OPTIONAL_HEADER.Magic != 0x010B:
            parser.error("expected a 32-bit x86 Windows executable (PE32)")
        pe.parse_data_directories(directories=[
            pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_IMPORT"],
            pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_DELAY_IMPORT"],
        ])
    except (OSError, pefile.PEFormatError) as error:
        parser.error(str(error))

    print(f"File: {args.executable.name}")
    print(f"SHA-256: {hashlib.sha256(data).hexdigest()}")
    print(f"Image base: 0x{pe.OPTIONAL_HEADER.ImageBase:08x}")
    entry_point = pe.OPTIONAL_HEADER.ImageBase + pe.OPTIONAL_HEADER.AddressOfEntryPoint
    print(f"Entry point: 0x{entry_point:08x}")
    print_imports(pe, "DIRECTORY_ENTRY_IMPORT", "Static imports")
    print_imports(pe, "DIRECTORY_ENTRY_DELAY_IMPORT", "Delay-loaded imports")


if __name__ == "__main__":
    main()
