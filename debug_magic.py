# Check magic bytes
import os


def check_file(filename):
    with open(filename, "rb") as f:
        magic = f.read(8)
        print(f"File: {filename}")
        print(f"Magic bytes (hex): {magic.hex()}")

        # Check for OLE2
        if magic[:4] == b"\xd0\xcf\x11\xe0":
            print("Type: OLE2 (.xls)")
        # Check for ZIP (XLSX)
        elif magic[:2] == b"PK":
            print("Type: ZIP (.xlsx)")
        else:
            print("Type: Unknown")
        print()


check_file("F:/Google Drive/yourhour_data/YourHour Usage Data Sheet.xlsx")
check_file("F:/Google Drive/yourhour_data/YourHour Usage Data Sheet.converted.xlsx")

# Also check if original .xls exists
for f in os.listdir("F:/Google Drive/yourhour_data/"):
    print(f"Found: {f}")
